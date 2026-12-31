"""Transforme les événements bruts en liste d'actions (thread-safe)."""
from __future__ import annotations

import threading

from . import model as m
from .events import InputEvent
from .model import Action

IDLE, RECORDING, PAUSED = "idle", "recording", "paused"
VK_TAB = 0x09
ALT_VKS = (0x12, 0xA4, 0xA5)


class Recorder:
    def __init__(self, record_moves: bool = True, move_interval_ms: int = 15,
                 camera_mode: str = "never", ignore_alt_tab: bool = False):
        self.record_moves = record_moves
        self.move_interval_ms = move_interval_ms
        self.camera_mode = camera_mode
        self.ignore_alt_tab = ignore_alt_tab
        self.state = IDLE
        self._lock = threading.RLock()
        self._reset(0)

    def _reset(self, t: float) -> None:
        self.actions: list[Action] = []
        self._clock = 0.0  # temps enregistré (pauses exclues) de la dernière action
        self._offset = t
        self._paused_at = 0.0
        self._keys: dict[tuple, Action] = {}
        self._buttons: dict[str, tuple] = {}
        self._pending_move: InputEvent | None = None
        self._last_move = -1e12
        self._raw = [0, 0]
        self._raw_t = 0.0
        self._switching = False  # Alt+Tab en cours, non enregistré

    def start(self, t: float) -> None:
        with self._lock:
            self._reset(t)
            self.state = RECORDING

    def _emit(self, t: float, action: Action) -> None:
        now = max(self._clock, round(t - self._offset))
        action.delay = int(now - self._clock)
        self._clock = now
        self.actions.append(action)

    def _relative(self) -> bool:
        return self.camera_mode == "always" or (
            self.camera_mode == "right_button" and "right" in self._buttons)

    def _flush(self) -> None:
        """Écrit le mouvement en attente avant toute autre action."""
        if self._pending_move:
            ev, self._pending_move = self._pending_move, None
            self._emit(ev.t, Action(m.MOVE, x=ev.x, y=ev.y))
        if self._raw != [0, 0]:
            self._emit(self._raw_t, Action(m.MOVE_REL, dx=self._raw[0], dy=self._raw[1]))
            self._raw = [0, 0]

    def feed(self, ev: InputEvent) -> None:
        with self._lock:
            if self.state != RECORDING:
                return
            if self._switching:
                if ev.kind == "key" and ev.vk in ALT_VKS and not ev.down:
                    self._switching = False
                return
            if self.ignore_alt_tab and ev.kind == "key" and ev.down and ev.vk == VK_TAB and self._drop_alt():
                return
            if ev.kind == "move":
                if self.record_moves and not ev.own_window and not self._relative():
                    if ev.t - self._last_move >= self.move_interval_ms:
                        self._pending_move = None
                        self._emit(ev.t, Action(m.MOVE, x=ev.x, y=ev.y))
                        self._last_move = ev.t
                    else:
                        self._pending_move = ev
            elif ev.kind == "raw":
                if self.record_moves and not ev.own_window and self._relative() and (ev.dx or ev.dy):
                    self._raw[0] += ev.dx
                    self._raw[1] += ev.dy
                    self._raw_t = ev.t
                    if ev.t - self._last_move >= self.move_interval_ms:
                        self._flush()
                        self._last_move = ev.t
            elif ev.kind == "key":
                self._key(ev)
            elif ev.kind == "button":
                self._button(ev)
            elif ev.kind == "scroll" and not ev.own_window:
                self._flush()
                self._emit(ev.t, Action(m.SCROLL, x=ev.x, y=ev.y, amount=ev.amount,
                                        horizontal=ev.horizontal))

    def _drop_alt(self) -> bool:
        """Retire l'appui sur Alt déjà noté quand il s'avère ouvrir un Alt+Tab."""
        held = [key for key in self._keys if key[0] in ALT_VKS]
        if not held:
            return False
        self._flush()
        for key in held:
            action = self._keys.pop(key)
            index = next(i for i, a in enumerate(self.actions) if a is action)
            del self.actions[index]
            if index < len(self.actions):
                self.actions[index].delay += action.delay
            else:
                self._clock -= action.delay
        self._switching = True
        return True

    def _key(self, ev: InputEvent) -> None:
        key = (ev.vk, ev.scan, ev.ext)
        if ev.down:
            if ev.own_window or key in self._keys:  # répétition automatique ignorée
                return
            self._flush()
            action = Action(m.KEY_DOWN, vk=ev.vk, scan=ev.scan, ext=ev.ext, name=ev.name)
            self._keys[key] = action
            self._emit(ev.t, action)
        elif self._keys.pop(key, None):  # relâchement sans appui : ignoré
            self._flush()
            self._emit(ev.t, Action(m.KEY_UP, vk=ev.vk, scan=ev.scan, ext=ev.ext, name=ev.name))

    def _button(self, ev: InputEvent) -> None:
        if ev.down:
            if ev.own_window or ev.button in self._buttons:
                return
            self._flush()
            self._buttons[ev.button] = (ev.x, ev.y)
            self._emit(ev.t, Action(m.MOUSE_DOWN, button=ev.button, x=ev.x, y=ev.y))
        elif ev.button in self._buttons:
            self._flush()
            x, y = (ev.x, ev.y) if not ev.own_window else self._buttons[ev.button]
            del self._buttons[ev.button]
            self._emit(ev.t, Action(m.MOUSE_UP, button=ev.button, x=x, y=y))

    def add(self, t: float, action: Action) -> bool:
        """Insère une action construite ailleurs (attente de couleur)."""
        with self._lock:
            if self.state != RECORDING:
                return False
            self._flush()
            self._emit(t, action)
            return True

    def _release_held(self, t: float) -> None:
        self._flush()
        for action in list(self._keys.values()):
            self._emit(t, Action(m.KEY_UP, vk=action.vk, scan=action.scan, ext=action.ext,
                                 name=action.name))
        for button, (x, y) in list(self._buttons.items()):
            self._emit(t, Action(m.MOUSE_UP, button=button, x=x, y=y))
        self._keys.clear()
        self._buttons.clear()

    def pause(self, t: float) -> None:
        with self._lock:
            if self.state == RECORDING:
                self._release_held(t)
                self._paused_at = t
                self.state = PAUSED

    def resume(self, t: float) -> None:
        with self._lock:
            if self.state == PAUSED:
                self._switching = False
                self._offset += t - self._paused_at
                self.state = RECORDING

    def stop(self, t: float) -> list[Action]:
        with self._lock:
            if self.state == IDLE:
                return []
            if self.state == RECORDING:
                self._release_held(t)
            self.state = IDLE
            return compact(self.actions)

    def snapshot(self) -> list[Action]:
        with self._lock:
            return list(self.actions)


def compact(actions: list[Action]) -> list[Action]:
    """Fusionne appui + relâchement en un « clic » ou une « touche » (à 3 px près)."""
    result: list[Action] = []
    i = 0
    while i < len(actions):
        a = actions[i]
        j, extra = i + 1, 0
        if a.type == m.MOUSE_DOWN:  # les tremblements de la souris n'en font pas un glisser
            while j < len(actions) and actions[j].type == m.MOVE and _near(a, actions[j]):
                extra += actions[j].delay
                j += 1
        b = actions[j] if j < len(actions) else None
        if b and a.type == m.MOUSE_DOWN and b.type == m.MOUSE_UP and a.button == b.button and _near(a, b):
            result.append(Action(m.CLICK, delay=a.delay, button=a.button, x=a.x, y=a.y,
                                 hold=extra + b.delay))
            i = j + 1
        elif (b and a.type == m.KEY_DOWN and b.type == m.KEY_UP
              and (a.vk, a.scan, a.ext) == (b.vk, b.scan, b.ext)):
            result.append(Action(m.KEY_TAP, delay=a.delay, vk=a.vk, scan=a.scan, ext=a.ext,
                                 name=a.name, hold=b.delay))
            i = j + 1
        else:
            result.append(a)
            i += 1
    return result


def _near(a: Action, b: Action) -> bool:
    return abs(a.x - b.x) <= 3 and abs(a.y - b.y) <= 3
