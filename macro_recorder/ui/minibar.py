"""Petite barre toujours visible, qui ne prend jamais le focus au programme utilisé."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QWidget


class MiniBar(QWidget):
    def __init__(self, record, play, pause, stop, show_main):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
                         | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_StyledBackground)
        self.setObjectName("minibar")
        self._drag = None
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 6, 6, 6)
        self.dot = QLabel("●")
        self.text = QLabel("Prêt")
        self.text.setFixedWidth(220)
        layout.addWidget(self.dot)
        layout.addWidget(self.text)
        self.buttons = {}
        for key, symbol, tip, slot in (("record", "●", "Enregistrer / terminer", record),
                                       ("play", "▶", "Lecture", play), ("pause", "⏸", "Pause", pause),
                                       ("stop", "■", "Arrêter", stop), ("show", "⤢", "Ouvrir la fenêtre", show_main)):
            button = QPushButton(symbol)
            button.setFocusPolicy(Qt.NoFocus)
            button.setToolTip(tip)
            button.setFixedWidth(34)
            button.clicked.connect(lambda _=False, f=slot: f())
            layout.addWidget(button)
            self.buttons[key] = button

    def show_status(self, color: str, text: str) -> None:
        self.dot.setStyleSheet(f"color: {color};")
        self.text.setText(self.text.fontMetrics().elidedText(text, Qt.ElideRight, 216))

    def mousePressEvent(self, event):
        self._drag = event.globalPosition().toPoint() - self.pos()

    def mouseMoveEvent(self, event):
        if self._drag is not None:
            self.move(event.globalPosition().toPoint() - self._drag)

    def mouseReleaseEvent(self, event):
        self._drag = None
