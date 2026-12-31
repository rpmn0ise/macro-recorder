"""Détection des raccourcis globaux à partir des événements clavier bruts."""
from __future__ import annotations

from ..i18n import tr

ACTIONS = ("record", "play", "pause", "stop", "color")
MODIFIER_VKS = {0x10: "shift", 0xA0: "shift", 0xA1: "shift", 0x11: "ctrl", 0xA2: "ctrl",
                0xA3: "ctrl", 0x12: "alt", 0xA4: "alt", 0xA5: "alt", 0x5B: "win", 0x5C: "win"}
DEFAULT_BINDINGS = {
    "record": {"vk": 0x75, "mods": [], "name": "F6"},
    "play": {"vk": 0x76, "mods": [], "name": "F7"},
    "pause": {"vk": 0x77, "mods": [], "name": "F8"},
    "stop": {"vk": 0x78, "mods": [], "name": "F9"},
    "color": {"vk": 0x79, "mods": [], "name": "F10"},
}


# Touches dont le nom se traduit ; les autres gardent le nom donné par la disposition du clavier.
NAMED_VKS = {0x08: "backspace", 0x09: "tab", 0x0D: "enter", 0x10: "shift", 0x11: "ctrl", 0x12: "alt",
             0x13: "pause", 0x14: "capslock", 0x1B: "esc", 0x20: "space", 0x21: "pageup", 0x22: "pagedown",
             0x23: "end", 0x24: "home", 0x25: "left", 0x26: "up", 0x27: "right", 0x28: "down",
             0x2C: "printscreen", 0x2D: "insert", 0x2E: "delete", 0x5B: "lwin", 0x5C: "rwin", 0x5D: "menu",
             0x90: "numlock", 0x91: "scrolllock", 0xA0: "lshift", 0xA1: "rshift", 0xA2: "lctrl",
             0xA3: "rctrl", 0xA4: "lalt", 0xA5: "ralt"}


def action_label(action: str) -> str:
    return tr(f"action.{action}")


def key_label(vk: int, name: str = "") -> str:
    """Nom affiché d'une touche ; le nom enregistré dans les fichiers n'est pas modifié."""
    if vk in NAMED_VKS:
        return tr(f"key.{NAMED_VKS[vk]}")
    if 0x60 <= vk <= 0x69:
        return tr("key.numpad", digit=vk - 0x60)
    return name or f"VK {vk}"


def describe(binding: dict) -> str:
    return "+".join([tr(f"mod.{x}") for x in binding["mods"]]
                    + [key_label(binding.get("vk", 0), binding["name"])])


def single_letter(binding: dict) -> bool:
    """Lettre sans modificateur : interdite comme raccourci global."""
    return not binding["mods"] and 0x41 <= binding["vk"] <= 0x5A


def matches(binding: dict, pressed: set, action: str) -> bool:
    wanted = set(binding["mods"])
    # L'arrêt d'urgence passe même si le jeu fait maintenir Maj, Ctrl, etc.
    return wanted == pressed or (action == "stop" and wanted <= pressed)


class HotkeyMatcher:
    def __init__(self, bindings: dict):
        self.bindings = bindings
        self.extra: dict = {}  # raccourcis propres à des macros : « macro:<id> »
        self._mods: set[int] = set()
        self._swallowed: set[int] = set()

    def is_hotkey_vk(self, vk: int) -> bool:
        return any(b["vk"] == vk for b in self.bindings.values())

    def release(self, vk: int) -> None:
        """Annule l'interception d'une touche finalement laissée au programme."""
        self._swallowed.discard(vk)

    def process(self, vk: int, down: bool) -> tuple[str | None, bool]:
        """Renvoie (action déclenchée, événement à intercepter)."""
        if vk in MODIFIER_VKS:
            (self._mods.add if down else self._mods.discard)(vk)
            return None, False
        if not down:
            if vk in self._swallowed:
                self._swallowed.discard(vk)
                return None, True
            return None, False
        if vk in self._swallowed:  # répétition automatique
            return None, True
        pressed = {MODIFIER_VKS[m] for m in self._mods}
        for action, binding in [*self.bindings.items(), *self.extra.items()]:
            if binding["vk"] != vk:
                continue
            if matches(binding, pressed, action):
                self._swallowed.add(vk)
                return action, True
        return None, False


def macro_hotkey_error(binding: dict, global_bindings: dict, macros: list, own_id: str) -> str | None:
    """Explique pourquoi un raccourci de macro est refusé, sinon None."""
    vk, mods = binding["vk"], set(binding["mods"])
    if not mods and not (0x60 <= vk <= 0x87):
        return tr("hotkey.need_modifier")
    for action, other in global_bindings.items():
        if other["vk"] == vk and (action == "stop" or set(other["mods"]) == mods):
            return tr("hotkey.used_by_action", name=action_label(action))
    for macro in macros:
        h = macro.hotkey
        if macro.id != own_id and h and h["vk"] == vk and set(h["mods"]) == mods:
            return tr("hotkey.used_by_macro", name=macro.name)
    return None


def global_conflicts(global_bindings: dict, macros: list) -> list:
    """Macros dont le raccourci serait écrasé par ces raccourcis globaux."""
    return [x for x in macros if x.hotkey and any(
        b["vk"] == x.hotkey["vk"] and (a == "stop" or set(b["mods"]) == set(x.hotkey["mods"]))
        for a, b in global_bindings.items())]
