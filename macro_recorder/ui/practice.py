"""Zone d'entraînement du tutoriel : boutons factices et curseur simulé, rien ne sort de la fenêtre."""
from __future__ import annotations

from PySide6.QtCore import QEvent, QPoint, QPointF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPainter, QPolygonF
from PySide6.QtWidgets import QFrame, QLabel, QPushButton, QWidget

from ..i18n import tr
from .theme import ACCENT

MENU_DELAY_MS = 1500
MENU_COLOR = "#2E9E5B"


class Ghost(QWidget):
    """Curseur dessiné pendant la lecture simulée."""

    def __init__(self, parent):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.resize(20, 24)

    def paintEvent(self, _):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor(ACCENT))
        painter.setPen(QColor("#FFFFFF"))
        painter.drawPolygon(QPolygonF([QPointF(*p) for p in (
            (1, 1), (1, 19), (6, 15), (10, 22), (13, 20), (9, 13), (16, 13))]))


class PracticeZone(QFrame):
    clicked = Signal(str, QPoint)  # nom du bouton, centre dans la zone

    def __init__(self):
        super().__init__(objectName="practice")
        self.setFixedWidth(270)
        self.setMinimumHeight(210)
        title = QLabel(tr("practice.title"), self, objectName="cardTitle")
        title.move(16, 12)
        note = QLabel(tr("practice.note"), self, objectName="muted")
        note.setStyleSheet("font-size: 11px;")
        note.move(16, 36)
        self.buttons: dict[str, QPushButton] = {}
        for i, name in enumerate(("1", "2", "3")):
            self._button(name, tr("practice.button", number=name), 16 + i * 82, 66, 74)
        self._button("menu", tr("practice.menu"), 16, 118, 238)
        self._button("ok", tr("practice.ok"), 16, 164, 238)
        self.buttons["ok"].setStyleSheet(f"background: {MENU_COLOR}; color: white; font-weight: 700;")
        self.menu_timer = QTimer(self, singleShot=True, interval=MENU_DELAY_MS)
        self.menu_timer.timeout.connect(self.buttons["ok"].show)
        self.ghost = Ghost(self)
        self.hits: list[str] = []
        self.reset()

    def _button(self, name: str, text: str, x: int, y: int, width: int) -> None:
        button = QPushButton(text, self)
        button.setFocusPolicy(Qt.NoFocus)
        button.setStyleSheet("padding: 4px;")
        button.setGeometry(x, y, width, 38)
        button.clicked.connect(lambda _=False, n=name: self._hit(n))
        self.buttons[name] = button

    def show_menu_buttons(self, show: bool) -> None:
        self.buttons["menu"].setVisible(show)

    def reset(self) -> None:
        self.hits.clear()
        self.menu_timer.stop()
        self.buttons["ok"].hide()
        self.ghost.hide()

    def center(self, name: str) -> QPoint:
        return self.buttons[name].geometry().center()

    def _hit(self, name: str) -> None:
        self.hits.append(name)
        if name == "menu":
            self.buttons["ok"].hide()
            self.menu_timer.start()
        elif name == "ok":
            self.buttons["ok"].hide()
        self.clicked.emit(name, self.center(name))

    def replay_click(self, x: int, y: int) -> None:
        self.ghost.move(x, y)
        self.ghost.show()
        self.ghost.raise_()
        target = next((b for b in self.buttons.values()
                       if not b.isHidden() and b.geometry().contains(x, y)), None)
        if target:
            target.click()
            target.setDown(True)  # retour visuel de l'appui
            QTimer.singleShot(150, lambda: target.setDown(False))

    def event(self, ev):
        if ev.type() == QEvent.Hide:
            self.menu_timer.stop()
        return super().event(ev)
