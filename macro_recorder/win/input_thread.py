"""Thread de capture : hooks bas niveau + Raw Input, avec sa boucle de messages."""
from __future__ import annotations

import ctypes as C
import os
import threading
import time
from typing import Callable

from ..core.events import InputEvent
from ..core.log import log
from ..i18n import tr
from . import defs as d
from .api import HOOKPROC, kernel32, user32
from .backend import key_name


def now_ms() -> float:
    return time.perf_counter() * 1000


class InputThread:
    """`on_event(ev) -> bool` : True pour intercepter l'événement (raccourci global).

    Le rappel doit rester très court : Windows retire un hook trop lent.
    """

    def __init__(self, on_event: Callable[[InputEvent], bool],
                 on_error: Callable[[str], None] = lambda message: None):
        self.on_event = on_event
        self.on_error = on_error
        self.error = ""
        self._reported: set = set()
        self._ready = threading.Event()
        self._thread_id = 0
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        self._ready.clear()
        self._thread = threading.Thread(target=self._run, name="capture", daemon=True)
        self._thread.start()
        if not self._ready.wait(5) or self.error:
            raise OSError(self.error or tr("win.thread_timeout"))

    def _report(self, exc: Exception) -> None:
        """Journalise et signale chaque erreur distincte une seule fois (le hook doit rester rapide)."""
        self.error = str(exc)
        key = (type(exc).__name__, self.error)
        if key in self._reported:
            return
        self._reported.add(key)
        log.error("Erreur de capture : %s: %s", *key, exc_info=exc)
        if self._ready.is_set():  # au démarrage, start() lève l'erreur lui-même
            self.on_error(f"{key[0]} : {key[1]}")

    def stop(self) -> None:
        if self._thread and self._thread.is_alive():
            user32.PostThreadMessageW(self._thread_id, d.WM_QUIT, 0, 0)
            self._thread.join(2)

    def _own(self, hwnd) -> bool:
        pid = d.DWORD()
        user32.GetWindowThreadProcessId(hwnd, C.byref(pid))
        return pid.value == os.getpid()

    def _keyboard(self, code: int, wparam: int, lparam: int) -> int:
        if code == 0:
            try:
                k = C.cast(lparam, C.POINTER(d.KBDLLHOOKSTRUCT)).contents
                # 0x21D : faux Ctrl gauche que Windows ajoute devant AltGr.
                if k.dwExtraInfo != d.SIGNATURE and k.scanCode != 0x21D and k.vkCode != 0xE7:
                    ext = bool(k.flags & d.LLKHF_EXTENDED)
                    ev = InputEvent("key", now_ms(), down=wparam in (d.WM_KEYDOWN, d.WM_SYSKEYDOWN),
                                    vk=k.vkCode, scan=k.scanCode, ext=ext,
                                    name=key_name(k.vkCode, k.scanCode, ext),
                                    own_window=self._own(user32.GetForegroundWindow()))
                    if self.on_event(ev):
                        return 1
            except Exception as exc:  # une exception ne doit jamais bloquer le clavier
                self._report(exc)
        return user32.CallNextHookEx(None, code, wparam, lparam)

    def _mouse(self, code: int, wparam: int, lparam: int) -> int:
        if code == 0:
            try:
                s = C.cast(lparam, C.POINTER(d.MSLLHOOKSTRUCT)).contents
                if s.dwExtraInfo != d.SIGNATURE:
                    ev = InputEvent("move", now_ms(), x=s.pt.x, y=s.pt.y)
                    high = C.c_int16(s.mouseData >> 16).value
                    if wparam in d.BUTTON_MESSAGES:
                        ev.kind, (ev.button, ev.down) = "button", d.BUTTON_MESSAGES[wparam]
                    elif wparam in (d.WM_XBUTTONDOWN, d.WM_XBUTTONUP):
                        ev.kind, ev.down = "button", wparam == d.WM_XBUTTONDOWN
                        ev.button = "x1" if high == 1 else "x2"
                    elif wparam in (d.WM_MOUSEWHEEL, d.WM_MOUSEHWHEEL):
                        ev.kind, ev.amount = "scroll", high
                        ev.horizontal = wparam == d.WM_MOUSEHWHEEL
                    elif wparam != d.WM_MOUSEMOVE:
                        ev = None
                    if ev:
                        if ev.kind != "move":
                            ev.own_window = self._own(user32.WindowFromPoint(s.pt))
                        else:
                            ev.own_window = self._own(user32.GetForegroundWindow())
                        self.on_event(ev)
            except Exception as exc:
                self._report(exc)
        return user32.CallNextHookEx(None, code, wparam, lparam)

    def _raw(self, handle: int) -> None:
        data, size = d.RAWINPUT(), C.c_uint(C.sizeof(d.RAWINPUT))
        read = user32.GetRawInputData(handle, 0x10000003, C.byref(data), C.byref(size),
                                      C.sizeof(d.RAWINPUTHEADER))
        # type 0 = souris ; bit 0 de usFlags = coordonnées absolues (tablette, bureau à distance)
        if read not in (0, 0xFFFFFFFF) and data.header.dwType == 0 and not data.mouse.usFlags & 1:
            if data.mouse.ulExtraInformation != d.SIGNATURE:
                self.on_event(InputEvent("raw", now_ms(), dx=data.mouse.lLastX, dy=data.mouse.lLastY,
                                         own_window=self._own(user32.GetForegroundWindow())))

    def _run(self) -> None:
        hooks, window = [], None
        try:
            self._thread_id = kernel32.GetCurrentThreadId()
            msg = d.MSG()
            user32.PeekMessageW(C.byref(msg), None, 0, 0, 0)  # crée la file de messages
            module = kernel32.GetModuleHandleW(None)
            self._callbacks = (HOOKPROC(self._keyboard), HOOKPROC(self._mouse))
            for kind, callback in zip((d.WH_KEYBOARD_LL, d.WH_MOUSE_LL), self._callbacks):
                hook = user32.SetWindowsHookExW(kind, callback, module, 0)
                if not hook:
                    raise OSError(C.get_last_error(), tr("win.hook_failed"))
                hooks.append(hook)
            # Fenêtre « message only » (HWND_MESSAGE = -3) qui reçoit le Raw Input.
            window = user32.CreateWindowExW(0, "STATIC", None, 0, 0, 0, 0, 0,
                                            C.c_void_p(-3), None, module, None)
            device = d.RAWINPUTDEVICE(1, 2, 0x100, window)  # souris, RIDEV_INPUTSINK
            if not window or not user32.RegisterRawInputDevices(
                    C.byref(device), 1, C.sizeof(device)):
                raise OSError(C.get_last_error(), tr("win.raw_failed"))
            self._ready.set()
            while user32.GetMessageW(C.byref(msg), None, 0, 0) > 0:
                if msg.message == d.WM_INPUT:
                    try:
                        self._raw(msg.lParam)
                    except Exception as exc:
                        self._report(exc)
                user32.DispatchMessageW(C.byref(msg))
        except Exception as exc:
            self._report(exc)
            self._ready.set()
        finally:
            for hook in hooks:
                user32.UnhookWindowsHookEx(hook)
            if window:
                user32.DestroyWindow(window)
