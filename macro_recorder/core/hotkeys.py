"""Détection des raccourcis globaux à partir des événements clavier bruts."""
from __future__ import annotations

ACTIONS = ("record", "play", "pause", "stop", "color")
ACTION_LABELS = {"record": "Enregistrer", "play": "Lecture", "pause": "Pause", "stop": "Arrêt d'urgence",
                 "color": "Attente de couleur"}
MODIFIER_VKS = {0x10: "shift", 0xA0: "shift", 0xA1: "shift", 0x11: "ctrl", 0xA2: "ctrl",
                0xA3: "ctrl", 0x12: "alt", 0xA4: "alt", 0xA5: "alt", 0x5B: "win", 0x5C: "win"}
DEFAULT_BINDINGS = {
    "record": {"vk": 0x75, "mods": [], "name": "F6"},
    "play": {"vk": 0x76, "mods": [], "name": "F7"},
    "pause": {"vk": 0x77, "mods": [], "name": "F8"},
    "stop": {"vk": 0x78, "mods": [], "name": "F9"},
    "color": {"vk": 0x79, "mods": [], "name": "F10"},
}


def describe(binding: dict) -> str:
    return "+".join([m.capitalize() for m in binding["mods"]] + [binding["name"]])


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
            wanted = set(binding["mods"])
            # L'arrêt d'urgence passe même si le jeu fait maintenir Maj, Ctrl, etc.
            if wanted == pressed or (action == "stop" and wanted <= pressed):
                self._swallowed.add(vk)
                return action, True
        return None, False


def macro_hotkey_error(binding: dict, global_bindings: dict, macros: list, own_id: str) -> str | None:
    """Explique pourquoi un raccourci de macro est refusé, sinon None."""
    vk, mods = binding["vk"], set(binding["mods"])
    if not mods and not (0x60 <= vk <= 0x87):
        return "Ajoute Ctrl, Alt ou Maj (ou utilise une touche F ou du pavé numérique)."
    for action, other in global_bindings.items():
        if other["vk"] == vk and (action == "stop" or set(other["mods"]) == mods):
            return f"Déjà utilisé par « {ACTION_LABELS[action]} »."
    for macro in macros:
        h = macro.hotkey
        if macro.id != own_id and h and h["vk"] == vk and set(h["mods"]) == mods:
            return f"Déjà utilisé par la macro « {macro.name} »."
    return None
