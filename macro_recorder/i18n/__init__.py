"""Traductions de l'interface, indépendantes de Qt. Français par défaut et en repli."""
from __future__ import annotations

from . import en, fr

DEFAULT = "fr"
LANGUAGES = {"fr": fr.STRINGS, "en": en.STRINGS}
NAMES = {"fr": "Français", "en": "English"}  # jamais traduits
_current = DEFAULT


def set_language(code: str) -> None:
    global _current
    _current = code if code in LANGUAGES else DEFAULT


def language() -> str:
    return _current


def tr(key: str, /, **params) -> str:
    text = LANGUAGES[_current].get(key) or LANGUAGES[DEFAULT].get(key) or key
    return text.format(**params) if params else text


class Message:
    """Message conservé par sa clé : il suit un changement de langue."""

    def __init__(self, key: str, /, **params):
        self.key, self.params = key, params

    def __str__(self) -> str:
        return tr(self.key, **self.params)
