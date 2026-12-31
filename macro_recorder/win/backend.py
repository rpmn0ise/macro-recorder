"""Envoi d'événements (SendInput) et informations sur la fenêtre cible."""
from __future__ import annotations

import ctypes as C
import os

from . import defs as d
from .api import ENUMPROC, gdi32, kernel32, user32


def process_name(hwnd) -> tuple[int, str]:
    pid = d.DWORD()
    user32.GetWindowThreadProcessId(hwnd, C.byref(pid))
    handle = kernel32.OpenProcess(0x1000, False, pid.value)  # QUERY_LIMITED_INFORMATION
    if not handle:
        return pid.value, ""
    try:
        buffer = C.create_unicode_buffer(1024)
        size = d.DWORD(1024)
        if kernel32.QueryFullProcessImageNameW(handle, 0, buffer, C.byref(size)):
            return pid.value, os.path.basename(buffer.value)
        return pid.value, ""
    finally:
        kernel32.CloseHandle(handle)


def key_name(vk: int, scan: int, ext: bool) -> str:
    """Nom de la touche selon la disposition active (AZERTY, QWERTY...)."""
    if scan:
        buffer = C.create_unicode_buffer(64)
        if user32.GetKeyNameTextW((scan & 0xFF) << 16 | int(ext) << 24, buffer, 64):
            return buffer.value.capitalize()
    return f"VK {vk}"


class WinBackend:
    def __init__(self, settings):
        self.settings = settings
        self._focus_cache: tuple = (None, False)

    def _send(self, item: d.INPUT) -> None:
        if user32.SendInput(1, C.byref(item), C.sizeof(d.INPUT)) != 1:
            raise OSError(C.get_last_error(),
                          "Windows a refusé l'événement (fenêtre lancée en administrateur ?)")

    def _mouse(self, flags: int, dx: int = 0, dy: int = 0, data: int = 0) -> None:
        item = d.INPUT(type=d.INPUT_MOUSE)
        item.mi = d.MOUSEINPUT(dx, dy, data & 0xFFFFFFFF, flags, 0, d.SIGNATURE)
        self._send(item)

    def move_to(self, x: int, y: int) -> None:
        metric = user32.GetSystemMetrics
        self._mouse(d.MOUSEEVENTF_MOVE | d.MOUSEEVENTF_ABSOLUTE | d.MOUSEEVENTF_VIRTUALDESK,
                    d.normalize(x, metric(d.SM_XVIRTUALSCREEN), metric(d.SM_CXVIRTUALSCREEN)),
                    d.normalize(y, metric(d.SM_YVIRTUALSCREEN), metric(d.SM_CYVIRTUALSCREEN)))

    def move_by(self, dx: int, dy: int) -> None:
        self._mouse(d.MOUSEEVENTF_MOVE, dx, dy)

    def button(self, button: str, down: bool) -> None:
        press, release, data = d.BUTTON_FLAGS[button]
        self._mouse(press if down else release, data=data)

    def scroll(self, amount: int, horizontal: bool) -> None:
        self._mouse(d.MOUSEEVENTF_HWHEEL if horizontal else d.MOUSEEVENTF_WHEEL, data=amount)

    def key(self, vk: int, scan: int, ext: bool, down: bool) -> None:
        if not scan:
            scan = user32.MapVirtualKeyW(vk, 0)
        flags = 0 if down else d.KEYEVENTF_KEYUP
        if ext:
            flags |= d.KEYEVENTF_EXTENDEDKEY
        if scan and vk != 0x13:  # la touche Pause n'a pas de scan code exploitable
            vk, flags = 0, flags | d.KEYEVENTF_SCANCODE
        else:
            scan = 0
        item = d.INPUT(type=d.INPUT_KEYBOARD)
        item.ki = d.KEYBDINPUT(vk, scan & 0xFF, flags, 0, d.SIGNATURE)
        self._send(item)

    def combo_down(self, vk: int, mods: list) -> bool:
        codes = {"shift": (0x10,), "ctrl": (0x11,), "alt": (0x12,), "win": (0x5B, 0x5C)}
        down = lambda code: bool(user32.GetAsyncKeyState(code) & 0x8000)
        return down(vk) and all(any(down(c) for c in codes[mod]) for mod in mods)

    def pixel(self, x: int, y: int) -> int | None:
        """Couleur 0xRRGGBB d'un point de l'écran."""
        dc = user32.GetDC(None)
        if not dc:
            return None
        try:
            value = gdi32.GetPixel(dc, x, y)  # 0x00BBGGRR
        finally:
            user32.ReleaseDC(None, dc)
        if value == 0xFFFFFFFF:
            return None
        return (value & 0xFF) << 16 | (value & 0xFF00) | (value >> 16 & 0xFF)

    def cursor_pos(self) -> tuple:
        point = d.POINT()
        user32.GetCursorPos(C.byref(point))
        return point.x, point.y

    def modifiers_down(self) -> bool:
        return any(user32.GetAsyncKeyState(vk) & 0x8000 for vk in (0x10, 0x11, 0x12, 0x5B, 0x5C))

    # --- fenêtre cible ---
    def _is_target(self, hwnd) -> bool:
        return process_name(hwnd)[1].lower() == self.settings.target_process.strip().lower()

    def target_focused(self) -> bool:
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return False
        key = (hwnd, self.settings.target_process)
        if self._focus_cache[0] != key:  # évite d'ouvrir le processus toutes les 4 ms
            self._focus_cache = (key, self._is_target(hwnd))
        return self._focus_cache[1]

    def _find_target(self):
        foreground = user32.GetForegroundWindow()
        if foreground and self._is_target(foreground):
            return foreground
        found: list = []

        def visit(hwnd, _):
            if user32.IsWindowVisible(hwnd) and self._is_target(hwnd):
                found.append(hwnd)
                return 0
            return 1
        user32.EnumWindows(ENUMPROC(visit), 0)
        return found[0] if found else None

    def target_rect(self) -> dict | None:
        hwnd = self._find_target()
        if not hwnd or user32.IsIconic(hwnd):
            return None
        rect, origin = d.RECT(), d.POINT(0, 0)
        if not user32.GetClientRect(hwnd, C.byref(rect)) or not user32.ClientToScreen(hwnd, C.byref(origin)):
            return None
        if rect.right <= 0 or rect.bottom <= 0:
            return None
        return {"x": origin.x, "y": origin.y, "w": rect.right, "h": rect.bottom}

    def list_processes(self) -> list:
        """Programmes ayant une fenêtre visible, pour la liste des paramètres."""
        names: set = set()

        def visit(hwnd, _):
            if user32.IsWindowVisible(hwnd):
                pid, name = process_name(hwnd)
                if name and pid != os.getpid():
                    names.add(name)
            return 1
        user32.EnumWindows(ENUMPROC(visit), 0)
        return sorted(names, key=str.lower)

    def activate_target(self) -> None:
        hwnd = self._find_target()
        if hwnd:
            user32.SetForegroundWindow(hwnd)
