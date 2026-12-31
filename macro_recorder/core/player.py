"""Rejoue une macro dans un thread, avec pause, arrêt immédiat et relâchement garanti."""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field
from typing import Callable, Protocol

from ..i18n import Message
from . import model as m
from .hotkeys import MODIFIER_VKS, matches
from .log import log
from .model import Action, Macro

IDLE, PLAYING, PAUSED, WAITING_FOCUS = "idle", "playing", "paused", "waiting_focus"
MIN_HOLD_S = 0.03  # en dessous, un jeu peut ne pas voir l'appui (une image ≈ 16 ms)
SETTLE_S = 0.015
SLICE_S = 0.004


class Backend(Protocol):
    def move_to(self, x: int, y: int) -> None: ...
    def move_by(self, dx: int, dy: int) -> None: ...
    def button(self, button: str, down: bool) -> None: ...
    def key(self, vk: int, scan: int, ext: bool, down: bool) -> None: ...
    def scroll(self, amount: int, horizontal: bool) -> None: ...
    def target_rect(self) -> dict | None: ...
    def target_focused(self) -> bool: ...
    def combo_down(self, vk: int, mods: list) -> bool: ...
    def pixel(self, x: int, y: int) -> int | None: ...
    def modifiers_down(self) -> bool: ...


@dataclass
class PlayOptions:
    require_focus: bool = True
    window_relative: bool = True
    stop_binding: dict | None = None
    hotkeys: dict = field(default_factory=dict)  # combinaisons globales : jamais rejouées
    start_delay_s: float = 0
    library: dict = field(default_factory=dict)  # id -> Macro, pour « Lancer une macro »


MAX_DEPTH = 8
COLOR_POLL_S = 0.03


class _Stop(Exception):
    pass


class _Abort(Exception):
    pass


def color_matches(a: int, b: int, tolerance: int) -> bool:
    return all(abs((a >> s & 255) - (b >> s & 255)) <= tolerance for s in (16, 8, 0))


class Player:
    def __init__(self, backend: Backend, on_state: Callable[[str, str], None] = lambda s, r: None,
                 on_progress: Callable[[int, int], None] = lambda i, r: None):
        self.backend = backend
        self.on_state = on_state
        self.on_progress = on_progress
        self.state = IDLE
        self._stop = threading.Event()
        self._pause = threading.Event()
        self._thread: threading.Thread | None = None
        self._keys: dict[tuple, None] = {}
        self._buttons: dict[str, None] = {}
        self._position: tuple | None = None
        self._skipped: set = set()  # appuis non envoyés (raccourci global)
        self._camera_drag = False  # mouvements relatifs depuis le dernier clic droit enfoncé

    # --- commandes (appelables depuis n'importe quel thread) ---
    @property
    def running(self) -> bool:
        return bool(self._thread and self._thread.is_alive())

    def play(self, macro: Macro, options: PlayOptions) -> bool:
        if self.running or not macro.actions:
            return False
        self._stop.clear()
        self._pause.clear()
        snapshot = Macro.from_dict(macro.to_dict())
        snapshot.id = macro.id
        options.library = {k: Macro.from_dict(v.to_dict()) for k, v in options.library.items()}
        self._thread = threading.Thread(target=self._run, args=(snapshot, options), daemon=True)
        self._thread.start()
        return True

    def stop(self) -> None:
        self._stop.set()

    def toggle_pause(self) -> None:
        if self.running:
            (self._pause.clear if self._pause.is_set() else self._pause.set)()

    def join(self, timeout: float | None = None) -> None:
        if self._thread:
            self._thread.join(timeout)

    # --- thread de lecture ---
    def _set_state(self, state: str, reason: object = "") -> None:
        self.state = state
        self.on_state(state, reason)

    def _run(self, macro: Macro, opt: PlayOptions) -> None:
        reason = Message("player.finished")
        self._skipped = set()
        self._options = opt
        self._position = None
        try:
            self._set_state(PLAYING)
            self._sleep(opt.start_delay_s)
            # Raccourci avec Ctrl/Alt/Maj : attendre qu'ils soient relâchés.
            waited = 0.0
            while self.backend.modifiers_down() and waited < 2:
                self._sleep(0.02)
                waited += 0.02
            repetition = 0
            while macro.repeat_forever or repetition < macro.repeat_count:
                if repetition:
                    self._sleep(macro.repeat_delay_ms / 1000)
                self._checkpoint()
                self._run_actions(macro, macro.speed, (macro.id,), repetition)
                repetition += 1
                self._release_all()  # une macro éditée ne doit rien laisser enfoncé
                if macro.duration_ms() == 0 and not macro.repeat_delay_ms:
                    self._sleep(0.01)
        except _Stop:
            reason = Message("player.stopped")
        except _Abort as exc:
            reason = exc.args[0]
            log.warning("Lecture interrompue : %s", reason)
        except Exception as exc:  # affiché à l'utilisateur, jamais avalé
            reason = Message("player.error", error=exc)
            log.exception("Erreur de lecture")
        finally:
            self._release_all()
            self._set_state(IDLE, reason)

    def _run_actions(self, macro: Macro, speed: float, stack: tuple, repetition: int) -> None:
        transform = self._transform(macro)
        loops: list = []  # [index de début, passages restants]
        index = 0
        while index < len(macro.actions):
            action = macro.actions[index]
            if len(stack) == 1:
                self.on_progress(index, repetition)
            self._sleep(action.delay / 1000 / speed)
            if action.type == m.LOOP_START:
                loops.append([index, action.times])
            elif action.type == m.LOOP_END:
                if loops:
                    loops[-1][1] -= 1
                    if loops[-1][1] > 0:
                        index = loops[-1][0]
                    else:
                        loops.pop()
            elif action.type == m.RUN_MACRO:
                self._run_child(action, speed, stack, repetition)
            elif action.type == m.WAIT_COLOR:
                self._wait_color(action, transform)
            else:
                self._execute(action, speed, transform)
            index += 1
            # Une boucle non fermée s'arrête à la fin de la macro.
            if index == len(macro.actions) and loops:
                loops[-1][1] -= 1
                if loops[-1][1] > 0:
                    index = loops[-1][0] + 1
                else:
                    loops.pop()

    def _run_child(self, action: Action, speed: float, stack: tuple, repetition: int) -> None:
        child = self._options.library.get(action.macro_id)
        if not child:
            raise _Abort(Message("player.missing_macro", name=action.name))
        if child.id in stack or len(stack) >= MAX_DEPTH:
            raise _Abort(Message("player.recursion", name=child.name))
        for _ in range(action.times):
            self._sleep(0)
            self._run_actions(child, speed, stack + (child.id,), repetition)

    def _wait_color(self, action: Action, transform: Callable) -> None:
        x, y = transform(action.x, action.y)
        # Temps réel écoulé (lecture du pixel comprise), pauses exclues.
        started, blocked = time.perf_counter(), 0.0
        while True:
            blocked += self._checkpoint()
            found = self.backend.pixel(x, y)
            if found is not None and color_matches(found, action.color, action.tolerance):
                return
            remaining = action.timeout / 1000 - (time.perf_counter() - started - blocked)
            if remaining <= 0:
                if action.keep_going:
                    return
                raise _Abort(Message("player.color_timeout", color=f"{action.color:06X}", x=x, y=y))
            blocked += self._sleep(min(COLOR_POLL_S, remaining))

    def _transform(self, macro: Macro) -> Callable[[int, int], tuple]:
        """Recale les coordonnées si la fenêtre cible a bougé ou changé de taille."""
        origin = macro.window
        current = self.backend.target_rect() if (self._options.window_relative and origin) else None
        if not current or min(origin["w"], origin["h"], current["w"], current["h"]) <= 0:
            return lambda x, y: (x, y)

        def apply(x: int, y: int) -> tuple:
            rx, ry = x - origin["x"], y - origin["y"]
            if not (0 <= rx < origin["w"] and 0 <= ry < origin["h"]):
                return x, y  # hors fenêtre à l'enregistrement : coordonnées écran
            return (current["x"] + rx * current["w"] // origin["w"],
                    current["y"] + ry * current["h"] // origin["h"])
        return apply

    def _interrupted(self) -> str | None:
        stop = self._options.stop_binding
        if stop and self.backend.combo_down(stop["vk"], stop["mods"]):
            self._stop.set()  # filet de sécurité si le hook clavier ne répond plus
        if self._stop.is_set():
            raise _Stop
        if self._pause.is_set():
            return PAUSED
        if self._options.require_focus and not self.backend.target_focused():
            return WAITING_FOCUS
        return None

    def _checkpoint(self) -> float:
        """Bloque pendant pause / perte de focus. Renvoie la durée bloquée."""
        blocked = self._interrupted()
        if not blocked:
            return 0.0
        started = time.perf_counter()
        keys, buttons = list(self._keys), list(self._buttons)
        self._release_all()
        shown = None
        while blocked:
            if blocked != shown:
                shown = blocked
                self._set_state(blocked, "")
            time.sleep(0.02)
            blocked = self._interrupted()
        self._set_state(PLAYING)
        # Reprise : on remet ce que la macro maintenait.
        if buttons and self._position:
            self.backend.move_to(*self._position)
        for key in keys:
            self._press_key(*key)
        for button in buttons:
            self._press_button(button)
        return time.perf_counter() - started

    def _sleep(self, seconds: float) -> float:
        """Attend ; renvoie la durée passée bloqué (pause, perte de focus)."""
        deadline, total = time.perf_counter() + seconds, 0.0
        while True:
            blocked = self._checkpoint()
            deadline += blocked
            total += blocked
            remaining = deadline - time.perf_counter()
            if remaining <= 0:
                return total
            time.sleep(min(remaining, SLICE_S))

    # Chaque appui est noté AVANT l'envoi : même si l'envoi échoue, on le relâchera.
    def _press_key(self, vk: int, scan: int, ext: bool) -> None:
        self._keys[(vk, scan, ext)] = None
        self.backend.key(vk, scan, ext, True)

    def _release_key(self, vk: int, scan: int, ext: bool) -> None:
        self.backend.key(vk, scan, ext, False)
        self._keys.pop((vk, scan, ext), None)

    def _press_button(self, button: str) -> None:
        self._buttons[button] = None
        self.backend.button(button, True)

    def _release_button(self, button: str) -> None:
        self.backend.button(button, False)
        self._buttons.pop(button, None)

    def _release_all(self) -> None:
        for held, release in ((self._keys, lambda k: self.backend.key(*k, False)),
                              (self._buttons, lambda b: self.backend.button(b, False))):
            for item in list(held):
                for _ in range(3):
                    try:
                        release(item)
                        held.pop(item, None)
                        break
                    except Exception:
                        time.sleep(0.01)

    def _go(self, x: int, y: int, settle: bool) -> None:
        self._position = (x, y)
        if settle:  # certains jeux ignorent un clic sans mouvement préalable
            self.backend.move_to(x + 1, y)
        self.backend.move_to(x, y)
        if settle:
            self._sleep(SETTLE_S)

    def _is_global_hotkey(self, vk: int) -> bool:
        """La touche, avec les modificateurs que la macro maintient, forme-t-elle un raccourci ?"""
        pressed = {MODIFIER_VKS[k[0]] for k in self._keys if k[0] in MODIFIER_VKS}
        return any(b["vk"] == vk and matches(b, pressed, action)
                   for action, b in self._options.hotkeys.items())

    def _execute(self, a: Action, speed: float, transform: Callable) -> None:
        hold = max(MIN_HOLD_S, a.hold / 1000 / speed)
        if a.type in m.KEY_TYPES:
            key = (a.vk, a.scan, a.ext)
            if a.type == m.KEY_UP and key in self._skipped:
                self._skipped.discard(key)
                return
            if a.type != m.KEY_UP and self._is_global_hotkey(a.vk):
                if a.type == m.KEY_DOWN:
                    self._skipped.add(key)
                return
            if a.type == m.KEY_UP:
                self._release_key(a.vk, a.scan, a.ext)
                return
            self._press_key(a.vk, a.scan, a.ext)
            if a.type == m.KEY_TAP:
                self._sleep(hold)
                self._release_key(a.vk, a.scan, a.ext)
        elif a.type == m.MOVE:
            self._go(*transform(a.x, a.y), settle=False)
        elif a.type == m.MOVE_REL:
            self.backend.move_by(a.dx, a.dy)
            self._camera_drag = True
        elif a.type in m.MOUSE_TYPES:
            # Pendant une rotation de caméra le curseur est verrouillé : ne pas le déplacer.
            if not (a.type == m.MOUSE_UP and a.button == "right" and self._camera_drag):
                self._go(*transform(a.x, a.y), settle=True)
            if a.type == m.MOUSE_UP:
                self._release_button(a.button)
                return
            if a.button == "right":
                self._camera_drag = False
            self._press_button(a.button)
            if a.type == m.CLICK:
                self._sleep(hold)
                self._release_button(a.button)
        elif a.type == m.SCROLL:
            self._go(*transform(a.x, a.y), settle=False)
            self.backend.scroll(a.amount, a.horizontal)
