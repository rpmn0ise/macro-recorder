"""Événement d'entrée brut, indépendant du système."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class InputEvent:
    kind: str  # key | button | move | raw | scroll
    t: float  # millisecondes, horloge monotone
    down: bool = False
    x: int = 0
    y: int = 0
    dx: int = 0
    dy: int = 0
    button: str = "left"
    vk: int = 0
    scan: int = 0
    ext: bool = False
    name: str = ""
    amount: int = 0
    horizontal: bool = False
    own_window: bool = False  # vise la fenêtre de l'enregistreur
