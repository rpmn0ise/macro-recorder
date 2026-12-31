"""Paramètres persistants de l'application."""
from __future__ import annotations

import copy
from dataclasses import asdict, dataclass, field
from pathlib import Path

from ..i18n import DEFAULT, LANGUAGES
from .hotkeys import ACTIONS, DEFAULT_BINDINGS, single_letter
from .log import log
from .model import MacroError
from .storage import atomic_write_json, read_json


@dataclass
class Settings:
    hotkeys: dict = field(default_factory=lambda: copy.deepcopy(DEFAULT_BINDINGS))
    record_moves: bool = True
    move_interval_ms: int = 15
    camera_mode: str = "never"  # never | right_button | always (jeux)
    ignore_alt_tab: bool = False
    use_target: bool = False  # les trois réglages suivants n'agissent que si activé
    require_focus: bool = True
    target_process: str = ""
    window_relative: bool = True
    start_delay_s: int = 0
    record_delay_s: int = 0
    sounds: bool = True
    close_to_tray: bool = False
    show_minibar: bool = False
    sort_recent: bool = False
    accel_repeat_ms: int = 180
    accel_change_ms: int = 600
    language: str = DEFAULT
    last_macro: str = ""
    hide_moves: bool = True
    tutorial_seen: bool = False
    tutorial_done: list = field(default_factory=list)  # chapitres terminés

    @classmethod
    def load(cls, path: Path) -> "Settings":
        settings = cls()
        try:
            data = read_json(path)
        except MacroError:
            return settings
        if not isinstance(data, dict):
            return settings
        for key, default in asdict(settings).items():
            value = data.get(key)
            if key != "hotkeys" and type(value) is type(default):
                setattr(settings, key, value)
        hotkeys = data.get("hotkeys")
        if isinstance(hotkeys, dict):
            merged = {**settings.hotkeys, **{k: v for k, v in hotkeys.items() if k in ACTIONS}}
            if "color" not in hotkeys:  # anciens paramètres : trouver une touche libre
                used = {b.get("vk") for k, b in merged.items() if k != "color" and isinstance(b, dict)}
                for vk, name in ((0x79, "F10"), (0x7A, "F11"), (0x7B, "F12"), (0x7C, "F13")):
                    if vk not in used:
                        merged["color"] = {"vk": vk, "mods": [], "name": name}
                        break
            _replace_single_letters(merged)
            if valid_hotkeys(merged):
                settings.hotkeys = merged
        if settings.language not in LANGUAGES:
            settings.language = DEFAULT
        settings.move_interval_ms = max(5, min(100, settings.move_interval_ms))
        settings.start_delay_s = max(0, min(30, settings.start_delay_s))
        settings.record_delay_s = max(0, min(30, settings.record_delay_s))
        if settings.camera_mode not in ("right_button", "always", "never"):
            settings.camera_mode = "never"
        if not settings.target_process.strip():
            settings.use_target = False
        return settings

    def save(self, path: Path) -> None:
        atomic_write_json(path, asdict(self), backup=False)


def _replace_single_letters(hotkeys: dict) -> None:
    """Anciens paramètres avec une lettre seule : seul ce raccourci est remplacé."""
    for action in ACTIONS:
        b = hotkeys.get(action)
        if not (_well_formed(b) and single_letter(b)):
            continue
        used = {x.get("vk") for x in hotkeys.values() if isinstance(x, dict)}
        spares = [DEFAULT_BINDINGS[action]] + [{"vk": 0x70 + n - 1, "mods": [], "name": f"F{n}"}
                                               for n in range(13, 25)]
        hotkeys[action] = copy.deepcopy(next(x for x in spares if x["vk"] not in used))
        log.warning("Raccourci global « %s » d'une seule lettre remplacé par %s", action,
                    hotkeys[action]["name"])


def _well_formed(b) -> bool:
    return (isinstance(b, dict) and type(b.get("vk")) is int and 0 < b["vk"] < 256
            and isinstance(b.get("mods"), list) and isinstance(b.get("name"), str)
            and all(m in ("ctrl", "alt", "shift", "win") for m in b["mods"]))


def valid_hotkeys(hotkeys: dict) -> bool:
    """Tous les raccourcis globaux, complets et différents."""
    seen = set()
    for action in ACTIONS:
        b = hotkeys.get(action)
        if not _well_formed(b) or single_letter(b):
            return False
        seen.add(b["vk"])
    return len(seen) == len(ACTIONS)
