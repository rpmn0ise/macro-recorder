"""Relie capture, raccourcis, enregistreur et lecteur (sans dépendance à Qt)."""
from __future__ import annotations

import time
from typing import Callable

from ..i18n import Message
from .events import InputEvent
from .hotkeys import HotkeyMatcher
from .log import log
from .model import WAIT_COLOR, Action, Macro
from .player import Player, PlayOptions
from .recorder import IDLE, PAUSED, RECORDING, Recorder
from .settings import Settings


def now_ms() -> float:
    return time.perf_counter() * 1000


class Engine:
    def __init__(self, backend, settings: Settings, player: Player,
                 request: Callable[[str], None]):
        self.backend, self.settings, self.player = backend, settings, player
        self.request = request  # demande d'action à l'interface (thread-safe)
        self.recorder = Recorder()
        self.matcher = HotkeyMatcher(settings.hotkeys)
        self.hotkeys_enabled = True
        self.training = False  # tutoriel : les raccourcis ne touchent à rien de réel
        self.window: dict | None = None
        self.window_process = ""
        self.on_error: Callable[[object], None] = lambda message: None

    def on_event(self, ev: InputEvent) -> bool:
        """Appelé dans le thread de capture."""
        if ev.kind == "key":
            action, swallow = self.matcher.process(ev.vk, ev.down)
            if not self.hotkeys_enabled:
                return False  # un dialogue capture des touches : on laisse tout passer
            if self.training and action:
                self.request(action)
                return True
            if action == "color":
                if self._capture_color(ev):
                    return True
                self.matcher.release(ev.vk)
                return False
            if action == "stop":
                self.player.stop()  # immédiat, sans passer par l'interface
            if action:
                self.request(action)
            if swallow:
                return True
        self.recorder.feed(ev)
        return False

    def _capture_color(self, ev: InputEvent) -> bool:
        """F10 pendant l'enregistrement : « attendre la couleur sous la souris »."""
        if self.recorder.state != RECORDING:
            return False
        x, y = self.backend.cursor_pos()
        color = self.backend.pixel(x, y)
        if color is not None:
            self.recorder.add(ev.t, Action(WAIT_COLOR, x=x, y=y, color=color))
            self.request("color")
        else:
            log.warning("Couleur illisible en (%s, %s) pendant l'enregistrement", x, y)
            self.on_error(Message("capture.color_unreadable"))
        return True

    def apply_settings(self) -> None:
        self.matcher.bindings = self.settings.hotkeys

    def apply_library(self, macros: list) -> None:
        self.matcher.extra = {f"macro:{x.id}": x.hotkey for x in macros if x.hotkey}

    def start_recording(self) -> bool:
        if self.player.running or self.recorder.state != IDLE:
            return False
        s = self.settings
        self.recorder = Recorder(s.record_moves, s.move_interval_ms, s.camera_mode, s.ignore_alt_tab)
        self.window = self.backend.target_rect() if s.use_target else None
        self.window_process = s.target_process if self.window else ""
        self.recorder.start(now_ms())
        return True

    def stop_recording(self) -> list[Action]:
        return self.recorder.stop(now_ms())

    def toggle_pause(self) -> None:
        if self.recorder.state == RECORDING:
            self.recorder.pause(now_ms())
        elif self.recorder.state == PAUSED:
            self.recorder.resume(now_ms())
        else:
            self.player.toggle_pause()

    def play(self, macro: Macro, library: dict | None = None) -> bool:
        if self.recorder.state != IDLE:
            return False
        s = self.settings
        return self.player.play(macro, PlayOptions(
            require_focus=s.use_target and s.require_focus,
            # recalage seulement si la macro a été enregistrée sur ce même programme
            window_relative=(s.use_target and s.window_relative
                             and macro.window_process.lower() == s.target_process.lower()),
            stop_binding=s.hotkeys["stop"],
            hotkeys=dict(s.hotkeys),
            library=dict(library or {})))
