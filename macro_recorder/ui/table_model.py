"""Liste chronologique des actions (modèle Qt, fluide même avec des milliers de lignes)."""
from __future__ import annotations

from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt, Signal
from PySide6.QtGui import QColor

from ..i18n import tr
from ..core import model as m

HEADERS = ("number", "time", "delay", "action")


class ActionModel(QAbstractTableModel):
    delay_edited = Signal(int, int)  # index de l'action, nouveau délai

    def __init__(self):
        super().__init__()
        self.actions: list = []
        self.times: list[int] = []
        self.depths: list[int] = []
        self.rows: list[int] = []
        self.hide_moves = False
        self.editable = True

    def set_actions(self, actions: list) -> None:
        self.beginResetModel()
        self.actions = actions
        self.times, self.depths, elapsed, depth = [], [], 0, 0
        for action in actions:
            if action.type == m.LOOP_END:
                depth = max(0, depth - 1)
            self.depths.append(depth)
            if action.type == m.LOOP_START:
                depth += 1
            elapsed += action.delay
            self.times.append(elapsed)
            elapsed += action.hold
        self.rows = [i for i, a in enumerate(actions)
                     if not (self.hide_moves and a.type in (m.MOVE, m.MOVE_REL))]
        self.endResetModel()

    def rowCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self.rows)

    def columnCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(HEADERS)

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            return tr(f"table.{HEADERS[section]}")
        return None

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return None
        i = self.rows[index.row()]
        if role == Qt.DisplayRole:
            return (i + 1, m.format_ms(self.times[i]), f"{self.actions[i].delay} ms",
                    "      " * self.depths[i] + self.actions[i].label())[index.column()]
        if role == Qt.DecorationRole and index.column() == 3 and self.actions[i].type == m.WAIT_COLOR:
            return QColor(f"#{self.actions[i].color:06X}")
        if role == Qt.EditRole and index.column() == 2:
            return self.actions[i].delay
        if role == Qt.TextAlignmentRole and index.column() < 3:
            return int(Qt.AlignRight | Qt.AlignVCenter)
        return None

    def flags(self, index):
        flags = Qt.ItemIsEnabled | Qt.ItemIsSelectable
        if self.editable and index.column() == 2:
            flags |= Qt.ItemIsEditable
        return flags

    def setData(self, index, value, role=Qt.EditRole) -> bool:
        if role != Qt.EditRole or index.column() != 2:
            return False
        delay = max(0, min(m.MAX_DELAY_MS, int(value)))
        self.delay_edited.emit(self.rows[index.row()], delay)
        return True
