"""Guide utilisateur intégré : sommaire, recherche et pages."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                               QPushButton, QTextBrowser, QVBoxLayout, QWidget)

from ..i18n import tr
from ..core.hotkeys import describe
from .tutorial import CHAPTERS

# Textes dans i18n ; {record} {play} {pause} {stop} {color} sont remplacés par les touches configurées.
SECTIONS = ("quickstart", "screen", "record", "replay", "color", "edit", "chain", "accelerate",
            "organize", "hotkeys", "games", "settings", "trouble", "privacy")


class GuidePage(QWidget):
    tutorial_requested = Signal(str)

    def __init__(self):
        super().__init__()
        self.keys: dict = {}
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(18)
        card = QFrame(objectName="card")
        grid = QGridLayout(card)
        grid.setContentsMargins(18, 14, 18, 16)
        grid.setSpacing(10)
        grid.addWidget(QLabel(tr("guide.tutorials"), objectName="cardTitle"), 0, 0, 1, 3)
        self.tutorial_buttons: dict[str, QPushButton] = {}
        for i, chapter in enumerate(CHAPTERS):
            button = QPushButton(chapter.title)
            button.setFocusPolicy(Qt.NoFocus)
            button.setToolTip(chapter.summary)
            button.clicked.connect(lambda _=False, k=chapter.key: self.tutorial_requested.emit(k))
            grid.addWidget(button, 1 + i // 3, i % 3)
            self.tutorial_buttons[chapter.key] = button
        outer.addWidget(card)
        layout = QHBoxLayout()
        layout.setSpacing(18)
        outer.addLayout(layout, 1)
        side = QVBoxLayout()
        self.search = QLineEdit(placeholderText=tr("guide.search"))
        self.search.textChanged.connect(self._filter)
        self.topics = QListWidget()
        self.topics.addItems([tr(f"guide.{key}.title") for key in SECTIONS])
        self.topics.currentRowChanged.connect(self._show)
        self.search.setFixedWidth(240)
        self.topics.setFixedWidth(240)
        side.addWidget(self.search)
        side.addWidget(self.topics, 1)
        layout.addLayout(side)
        self.text = QTextBrowser()
        self.text.document().setDefaultStyleSheet(
            "h2 { color: #E8541F; } h3 { margin-top: 18px; } li { margin-bottom: 8px; } p { line-height: 140%; }")
        layout.addWidget(self.text, 1)

    def refresh(self, hotkeys: dict, done: list = ()) -> None:
        for chapter in CHAPTERS:
            mark = "✓  " if chapter.key in done else "▶  "
            self.tutorial_buttons[chapter.key].setText(mark + chapter.title)
        self.keys = {name: describe(binding) for name, binding in hotkeys.items()}
        row = max(0, self.topics.currentRow())
        self.topics.setCurrentRow(row)
        self._show(row)

    def page(self, row: int) -> str:
        key = SECTIONS[row]
        return f"<h2>{tr(f'guide.{key}.title')}</h2>{tr(f'guide.{key}.body').format(**self.keys)}"

    def _show(self, row: int) -> None:
        if row >= 0 and self.keys:
            self.text.setHtml(self.page(row))

    def _filter(self, needle: str) -> None:
        needle = needle.lower().strip()
        first = None
        for row, key in enumerate(SECTIONS):
            text = f"{tr(f'guide.{key}.title')} {tr(f'guide.{key}.body')}"
            hidden = bool(needle) and needle not in text.lower()
            self.topics.item(row).setHidden(hidden)
            if first is None and not hidden:
                first = row
        current = self.topics.currentRow()
        if first is not None and (current < 0 or self.topics.item(current).isHidden()):
            self.topics.setCurrentRow(first)
