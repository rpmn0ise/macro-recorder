"""Sons et icône (dessinée par le code : aucun fichier à embarquer)."""
from __future__ import annotations

import sys
import threading

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap

from .theme import ACCENT

TONES = {"tick": ((880, 60),), "start": ((1200, 120),), "stop": ((700, 90), (500, 120)),
         "done": ((900, 90), (1300, 140)), "mark": ((1500, 60),)}


def play_sound(name: str) -> None:
    if sys.platform != "win32":
        return
    import winsound

    def run():
        try:
            for frequency, duration in TONES[name]:
                winsound.Beep(frequency, duration)
        except RuntimeError:
            pass  # pas de sortie audio : le son est facultatif
    threading.Thread(target=run, daemon=True).start()


def app_icon(color: str = ACCENT) -> QIcon:
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor("#151618"))
    painter.drawRoundedRect(0, 0, 64, 64, 14, 14)
    painter.setBrush(QColor(color))
    painter.drawEllipse(16, 16, 32, 32)
    painter.end()
    return QIcon(pixmap)
