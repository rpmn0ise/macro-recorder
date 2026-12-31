"""Arbre de la bibliothèque : favoris, dossiers, recherche, tri."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QTreeWidget, QTreeWidgetItem

from ..i18n import tr
from ..core.hotkeys import describe

# Clés internes (indépendantes de la langue et des noms de dossiers choisis).
FAVORITES, NO_FOLDER = "fav", "none"
GROUP_ROLE = Qt.UserRole + 1


class Library(QTreeWidget):
    selected = Signal(str)

    def __init__(self):
        super().__init__()
        self.setHeaderHidden(True)
        self.setIndentation(12)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self._collapsed: set = set()
        self.currentItemChanged.connect(self._changed)
        self.itemCollapsed.connect(lambda i: self._collapsed.add(i.data(0, GROUP_ROLE)))
        self.itemExpanded.connect(lambda i: self._collapsed.discard(i.data(0, GROUP_ROLE)))

    def _changed(self, item, _previous) -> None:
        if item and item.data(0, Qt.UserRole):
            self.selected.emit(item.data(0, Qt.UserRole))

    def fill(self, macros: list, current: str | None, search: str = "", recent: bool = False) -> None:
        self.blockSignals(True)
        self.clear()
        needle = search.lower().strip()
        if recent:
            macros = sorted(macros, key=lambda x: -max(x.last_used, x.created))
        groups: dict = {}
        for macro in macros:
            if needle and needle not in f"{macro.name} {macro.description} {macro.folder}".lower():
                continue
            group = (FAVORITES if macro.favorite
                     else "dir:" + macro.folder if macro.folder else NO_FOLDER)
            groups.setdefault(group, []).append(macro)
        order = sorted(groups, key=lambda g: (g != FAVORITES, g == NO_FOLDER, g.lower()))
        chosen = None
        for group in order:
            flat = order == [NO_FOLDER]  # pas de dossiers : liste simple
            title = {FAVORITES: tr("library.favorites"), NO_FOLDER: tr("library.no_folder")}.get(group, group[4:])
            parent = self if flat else QTreeWidgetItem(self, [title])
            if not flat:
                parent.setFlags(Qt.ItemIsEnabled)
                parent.setData(0, GROUP_ROLE, group)
            for macro in groups[group]:
                key = f"   {describe(macro.hotkey)}" if macro.hotkey else ""
                item = QTreeWidgetItem(parent, [macro.name + key])
                item.setData(0, Qt.UserRole, macro.id)
                item.setToolTip(0, macro.description or macro.name)
                if macro.id == current:
                    chosen = item
            if not flat:
                parent.setExpanded(bool(needle) or group not in self._collapsed)
        if chosen:
            self.setCurrentItem(chosen)
        self.blockSignals(False)
