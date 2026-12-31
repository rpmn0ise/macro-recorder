"""Fenêtre principale."""
from __future__ import annotations

import copy
import re
import time
from pathlib import Path

from PySide6.QtCore import QObject, Qt, QTimer, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QCheckBox, QComboBox,
                               QDoubleSpinBox, QFrame, QHBoxLayout, QHeaderView, QLabel,
                               QLineEdit, QMainWindow, QMenu,
                               QPushButton, QScrollArea, QSizePolicy, QSpinBox, QStackedWidget, QSystemTrayIcon,
                               QTableView, QToolButton, QVBoxLayout, QWidget)

from .. import __version__, i18n
from ..i18n import Message, tr
from ..core import model as m
from ..core import player as pl
from ..core import recorder as rec
from ..core.engine import Engine
from ..core.hotkeys import action_label, describe, global_conflicts, macro_hotkey_error
from ..core.log import log
from ..core.storage import atomic_write_json, read_json
from . import popup
from .dialogs import AccelerateDialog, ActionDialog, HotkeyDialog, ScheduleDialog, SettingsPage, TrashDialog
from .guide import GuidePage
from .practice import PracticeZone
from .feedback import app_icon, play_sound
from .library import Library
from .minibar import MiniBar
from .table_model import ActionModel
from .theme import ACCENT, install_qt_language
from .tutorial import CHAPTERS, Tutorial

UNDO_LIMIT = 50
RECORD_COLOR, WAIT_TINT, IDLE_TINT = "#FF3B30", "#E8B01F", "#5B5F65"


class Bridge(QObject):
    """Fait passer les appels des threads de capture/lecture vers l'interface."""

    request = Signal(str)
    state = Signal(str, object)
    error = Signal(object)


class MainWindow(QMainWindow):
    def __init__(self, engine: Engine, store, bridge: Bridge, data_dir: Path):
        super().__init__()
        self.engine, self.store, self.bridge = engine, store, bridge
        self.settings = engine.settings
        self.settings_path = data_dir / "settings.json"
        self.recovery_path = data_dir / "recuperation.json"
        self.macros: list[m.Macro] = []
        self.current: m.Macro | None = None
        self.history: dict = {}  # id -> (annuler, rétablir)
        self.clipboard: list = []
        self.progress = (0, 0)
        self.playing_name = ""
        self.countdown: list | None = None  # [secondes restantes, action]
        self.schedule: tuple | None = None  # (heure prévue, id)
        self.recording_into: m.Macro | None = None
        self.insert_at: int | None = None
        self.quitting = False
        self._loading = False
        self.tutorial: Tutorial | None = None
        self.popups: list = []  # dialogues ouverts dans la fenêtre
        self.settings_page: SettingsPage | None = None
        self._message = Message("status.ready")
        self.capture_error = None  # à signaler dès que l'outil est libre
        self._shortcuts: list = []
        self.setWindowTitle("Macro Recorder")
        self.setWindowIcon(app_icon())
        self._fit_screen()
        self._build()
        self._build_tray()
        self.minibar = MiniBar(self.toggle_record, self.play, self.pause, self.stop, self.show_window)
        bridge.request.connect(self.on_request)
        bridge.state.connect(self.on_player_state)
        bridge.error.connect(self.on_capture_error)
        engine.on_error = bridge.error.emit
        engine.player.on_state = bridge.state.emit
        engine.player.on_progress = lambda i, r: setattr(self, "progress", (i, r))
        self.reload(self.settings.last_macro or None)
        self.countdown_timer = QTimer(self)
        self.countdown_timer.timeout.connect(self._count)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(200)
        self.recovery_timer = QTimer(self)
        self.recovery_timer.timeout.connect(self._save_recovery)
        self.recovery_timer.start(2000)
        self._apply_comfort()

    # ================================================================ construction
    def _fit_screen(self) -> None:
        """Taille adaptée à la zone utile (pixels logiques : la mise à l'échelle Windows est comprise)."""
        area = QApplication.primaryScreen().availableGeometry()
        width, height = min(1280, area.width() - 16), min(820, area.height() - 40)  # marge du cadre
        self.setMinimumSize(min(640, width), min(420, height))
        self.resize(width, height)
        self.move(area.x() + (area.width() - width) // 2, area.y())

    def _button(self, text, slot, accent=False, tip="") -> QPushButton:
        button = QPushButton(text)
        button.setFocusPolicy(Qt.NoFocus)
        button.clicked.connect(lambda _=False: slot())
        if accent:
            button.setObjectName("accent")
        button.setToolTip(tip)
        return button

    def _menu_button(self, text: str, entries: list) -> QToolButton:
        button = QToolButton(text=text)
        button.setFocusPolicy(Qt.NoFocus)
        button.setPopupMode(QToolButton.InstantPopup)
        menu = QMenu(button)
        for label, slot in entries:
            if label:
                menu.addAction(label).triggered.connect(lambda _=False, f=slot: f())
            else:
                menu.addSeparator()
        button.setMenu(menu)
        return button

    def _label(self, text, name="title") -> QLabel:
        label = QLabel(text)
        label.setObjectName(name)
        return label

    def _build(self) -> None:
        root = QWidget()
        self.setCentralWidget(root)
        wrapper = QVBoxLayout(root)
        wrapper.setContentsMargins(0, 0, 0, 0)
        content = QWidget()
        wrapper.addWidget(content)
        self.popup_root, self.popup_content = root, content
        outer = QVBoxLayout(content)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        self.scroll = QScrollArea(widgetResizable=True, frameShape=QFrame.NoFrame)
        outer.addWidget(self.scroll, 1)
        inner = QWidget()
        self.scroll.setWidget(inner)
        body = QHBoxLayout(inner)
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        body.addWidget(self._build_sidebar())

        self.pages = QStackedWidget()
        body.addWidget(self.pages, 1)
        self.editor = QWidget()
        column = self.column = QVBoxLayout(self.editor)
        column.setContentsMargins(28, 22, 28, 18)
        column.setSpacing(16)
        self.pages.addWidget(self.editor)

        def card() -> QVBoxLayout:
            frame = QFrame(objectName="card")
            box = QVBoxLayout(frame)
            box.setContentsMargins(18, 16, 18, 16)
            box.setSpacing(12)
            column.addWidget(frame)
            return box

        top = card()
        head = QHBoxLayout()
        head.setSpacing(10)
        self.star = self._button("☆", self.toggle_favorite, tip=tr("main.favorite"))
        self.star.setObjectName("star")
        self.name = QLineEdit(objectName="name", maxLength=120, placeholderText=tr("main.name_placeholder"))
        self.name.editingFinished.connect(self._meta_changed)
        self.hotkey_button = self._button(tr("main.hotkey"), self.set_hotkey,
                                          tip=tr("main.hotkey_tip"))
        self.macro_menu = self._menu_button(tr("main.macro_menu"), [
            (tr("main.duplicate"), self.duplicate_macro), (tr("main.set_folder"), self.set_folder),
            (tr("main.export"), self.export_macro), ("", None), (tr("main.delete"), self.delete_macro)])
        for w in (self.star, self.name, self.hotkey_button, self.macro_menu):
            head.addWidget(w, 1 if w is self.name else 0)
        top.addLayout(head)
        self.description = QLineEdit(maxLength=2000, placeholderText=tr("main.description_placeholder"))
        self.description.editingFinished.connect(self._meta_changed)
        top.addWidget(self.description)

        transport = card()
        controls = QHBoxLayout()
        controls.setSpacing(12)
        self.record_button = self._button(tr("main.record"), self.toggle_record, accent=True)
        self.play_button = self._button(tr("main.play"), self.play)
        self.pause_button = self._button(tr("main.pause"), self.pause)
        self.stop_button = self._button(tr("main.stop"), self.stop)
        for w in (self.record_button, self.play_button, self.pause_button, self.stop_button):
            w.setMinimumHeight(44)
            controls.addWidget(w, 1)
        transport.addLayout(controls)

        options = QHBoxLayout()
        self.clicks_only = QCheckBox(tr("main.clicks_only"))
        self.clicks_only.setFocusPolicy(Qt.NoFocus)
        self.clicks_only.setToolTip(tr("main.clicks_only_tip"))
        self.clicks_only.setChecked(not self.settings.record_moves)
        self.clicks_only.toggled.connect(lambda v: self._set_setting("record_moves", not v))
        self.minibar_check = QCheckBox(tr("main.minibar"))
        self.minibar_check.setFocusPolicy(Qt.NoFocus)
        self.minibar_check.setChecked(self.settings.show_minibar)
        self.minibar_check.toggled.connect(self._toggle_minibar)
        options.addWidget(self.clicks_only)
        options.addSpacing(14)
        options.addWidget(self.minibar_check)
        options.addStretch()
        self.schedule_button = self._button(tr("main.schedule"), self.schedule_play)
        options.addWidget(self.schedule_button)
        transport.addLayout(options)

        self.model = ActionModel()
        self.model.delay_edited.connect(self._delay_edited)
        self.table = QTableView()
        self.table.setModel(self.model)
        self.table.setMinimumHeight(170)  # petit écran : faire défiler plutôt qu'écraser la liste
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().hide()
        self.table.setShowGrid(False)
        self.table.verticalHeader().setDefaultSectionSize(34)
        header = self.table.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(QHeaderView.Interactive)
        for i, width in enumerate((56, 110, 110)):
            self.table.setColumnWidth(i, width)
        self.table.doubleClicked.connect(lambda ix: ix.column() != 2 and self.edit_action())
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._table_menu)
        self.guide = QLabel(objectName="guide", alignment=Qt.AlignCenter, wordWrap=True)
        self.stack = QStackedWidget()
        self.stack.addWidget(self.table)
        self.stack.addWidget(self.guide)
        middle = QHBoxLayout()
        middle.setSpacing(16)
        middle.addWidget(self.stack, 1)
        self.practice = PracticeZone()
        self.practice.hide()
        middle.addWidget(self.practice)
        column.addLayout(middle, 1)

        edit = QHBoxLayout()
        edit.setSpacing(8)
        self.edit_buttons = [
            self._button(tr("main.add"), self.add_action),
            self._button(tr("main.edit"), self.edit_action),
            self._button(tr("main.delete"), self.delete_actions, tip=tr("main.delete_tip")),
            self._button(tr("main.repeat"), self.wrap_loop, tip=tr("main.repeat_tip")),
            self._button(tr("main.insert"), self.record_insert, tip=tr("main.insert_tip")),
            self._button(tr("main.accelerate"), self.accelerate),
            self._button("↶", self.undo_edit, tip=tr("main.undo_tip")),
            self._button("↷", self.redo_edit, tip=tr("main.redo_tip"))]
        for w in self.edit_buttons:
            edit.addWidget(w)
        edit.addStretch()
        self.hide_moves = QCheckBox(tr("main.hide_moves"))
        self.hide_moves.setChecked(self.settings.hide_moves)
        self.model.hide_moves = self.settings.hide_moves
        self.hide_moves.toggled.connect(self._toggle_moves)
        column.addLayout(edit)

        for keys, slot in ((QKeySequence.Delete, self.delete_actions), (QKeySequence.Copy, self.copy_actions),
                           (QKeySequence.Cut, self.cut_actions), (QKeySequence.Paste, self.paste_actions),
                           ("Ctrl+D", self.duplicate_actions), ("Alt+Up", lambda: self.move_action(-1)),
                           ("Alt+Down", lambda: self.move_action(1))):
            QShortcut(QKeySequence(keys), self.table, slot, context=Qt.WidgetShortcut)
        # Ces raccourcis de fenêtre n'agissent que sur la page d'édition, sans dialogue ouvert.
        for old in self._shortcuts:
            old.setEnabled(False)
            old.deleteLater()
        self._shortcuts = []
        for keys, slot in ((QKeySequence.Undo, self.undo_edit), (QKeySequence("Ctrl+Y"), self.redo_edit),
                           (QKeySequence.New, self.new_macro), (QKeySequence.Find, self.search.setFocus)):
            self._shortcuts.append(QShortcut(keys, self, lambda f=slot: self._editing() and f()))

        repeat = QHBoxLayout()
        repeat.addWidget(self._label(tr("main.repetition")))
        self.mode = QComboBox()
        self.mode.addItems([tr("main.mode_count"), tr("main.mode_forever")])
        self.count = QSpinBox(minimum=1, maximum=1_000_000, suffix=" ×")
        self.speed = QDoubleSpinBox(minimum=0.1, maximum=10, singleStep=0.25, prefix=tr("main.speed"))
        self.gap = QSpinBox(minimum=0, maximum=m.MAX_DELAY_MS, singleStep=100,
                            prefix=tr("main.gap"), suffix=" ms")
        for w in (self.mode, self.count, self.speed, self.gap):
            repeat.addWidget(w)
        self.mode.currentIndexChanged.connect(self._meta_changed)
        for w in (self.count, self.speed, self.gap):
            w.valueChanged.connect(self._meta_changed)
        repeat.addStretch()
        column.addLayout(repeat)

        info = QHBoxLayout()
        info.addWidget(self.hide_moves)
        info.addStretch()
        self.duration = self._label("", "muted")
        info.addWidget(self.duration)
        column.addLayout(info)

        self.guide_page = GuidePage()
        self.guide_host, _ = self._page(tr("main.guide"), self.guide_page)
        self.guide_page.tutorial_requested.connect(self.start_tutorial)
        self.settings_host, self.settings_slot = self._page(tr("main.settings"))

        bottom = QWidget(objectName="bottombar")
        bottom.setAttribute(Qt.WA_StyledBackground)
        bar = QHBoxLayout(bottom)
        bar.setContentsMargins(20, 10, 20, 10)
        self.dot = QLabel("●")
        self.status = QLabel()
        self.shortcuts = self._label("", "muted")
        bar.addWidget(self.dot)
        bar.addWidget(self.status, 1)
        bar.addWidget(self.shortcuts)
        self.version = self._label(f"v{__version__}", "muted")
        bar.addSpacing(12)
        bar.addWidget(self.version)
        self.status.setMinimumWidth(80)
        self.shortcuts.setMinimumWidth(0)
        outer.addWidget(bottom)
        self._compact = None
        self._adapt()

    def _adapt(self) -> None:
        """Fenêtre étroite (petit écran, 150 %) : marges et boutons resserrés."""
        compact = self.width() < 1180 or self.height() < 720
        if compact == self._compact:
            return
        self._compact = compact
        self.sidebar.setFixedWidth(200 if compact else 260)
        margin = 10 if compact else 28
        self.column.setContentsMargins(margin, margin, margin, margin)
        self.centralWidget().setStyleSheet(
            "QPushButton, QToolButton { padding: 7px 7px; } QSpinBox, QDoubleSpinBox { min-width: 0; }"
            if compact else "")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if getattr(self, "scroll", None) is not None:
            self._adapt()

    def _page(self, title: str, body: QWidget | None = None) -> tuple:
        """Page secondaire : titre, retour, contenu."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 22, 28, 18)
        layout.setSpacing(18)
        head = QHBoxLayout()
        head.addWidget(self._label(title, "pageTitle"))
        head.addStretch()
        back = self._button(tr("main.back"), self.show_editor)
        head.addWidget(back)
        self.settings_back = back  # la dernière page créée est celle des paramètres
        layout.addLayout(head)
        slot = QVBoxLayout()
        layout.addLayout(slot, 1)
        if body:
            slot.addWidget(body)
        self.pages.addWidget(page)
        return page, slot

    def _build_sidebar(self) -> QWidget:
        sidebar = self.sidebar = QWidget(objectName="sidebar")
        sidebar.setAttribute(Qt.WA_StyledBackground)
        sidebar.setFixedWidth(260)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(16, 20, 16, 18)
        side.setSpacing(10)
        side.addWidget(self._label(tr("main.library_title")))
        self.search = QLineEdit(placeholderText=tr("main.search"))
        self.search.textChanged.connect(lambda _: self._fill_library())
        side.addWidget(self.search)
        self.sort = QComboBox()
        self.sort.addItems([tr("main.sort_name"), tr("main.sort_recent")])
        self.sort.setCurrentIndex(int(self.settings.sort_recent))
        self.sort.currentIndexChanged.connect(
            lambda i: (self._set_setting("sort_recent", bool(i)), self._fill_library()))
        side.addWidget(self.sort)
        self.list = Library()
        # différé : reconstruire l'arbre pendant son propre signal le ferait planter
        self.list.selected.connect(self._select, Qt.QueuedConnection)
        self.list.customContextMenuRequested.connect(self._library_menu)
        side.addWidget(self.list, 1)
        self.new_button = self._button(tr("main.new_macro"), self.new_macro, accent=True, tip="Ctrl+N")
        self.library_menu = self._menu_button(tr("main.library_menu"), [
            (tr("main.import"), self.import_macro), (tr("main.backup"), self.backup),
            (tr("main.restore"), self.restore), (tr("main.trash"), self.open_trash)])
        self.library_menu.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.settings_button = self._button(tr("main.settings"), self.open_settings)
        self.guide_button = self._button(tr("main.guide"), self.open_guide)
        for w in (self.new_button, self.library_menu):
            side.addWidget(w)
        side.addSpacing(10)
        for w in (self.settings_button, self.guide_button):
            side.addWidget(w)
        return sidebar

    def _build_tray(self) -> None:
        self.tray = None
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
        self.tray = QSystemTrayIcon(app_icon(), self)
        menu = QMenu(self)
        for label, slot in ((tr("tray.open"), self.show_window), (tr("tray.record"), self.toggle_record),
                            (tr("action.play"), self.play), (tr("tray.stop"), self.stop),
                            (tr("tray.quit"), self.quit)):
            menu.addAction(label).triggered.connect(lambda _=False, f=slot: f())
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(
            lambda why: why in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick) and self.show_window())
        self.tray.setToolTip("Macro Recorder")
        self.tray.show()

    # ================================================================ confort
    def _set_setting(self, key: str, value) -> None:
        setattr(self.settings, key, value)
        try:
            self.settings.save(self.settings_path)
        except OSError as exc:
            self._message = Message("status.settings_not_saved", error=exc)

    def retranslate(self) -> None:
        """Applique la langue sans redémarrer : l'interface est reconstruite, l'état est conservé."""
        i18n.set_language(self.settings.language)
        install_qt_language(QApplication.instance(), self.settings.language)
        self.minibar.close()
        self.minibar.deleteLater()
        if self.tray:
            self.tray.hide()
            self.tray.deleteLater()
        self._build()  # l'ancien contenu est détruit par setCentralWidget
        self._build_tray()
        self.minibar = MiniBar(self.toggle_record, self.play, self.pause, self.stop, self.show_window)
        self._apply_comfort()

    def on_capture_error(self, detail) -> None:
        self.capture_error = detail
        self._tick()

    def _show_capture_error(self) -> None:
        if self.capture_error is None or self._busy() or popup.is_open(self) or self.tutorial:
            return
        detail, self.capture_error = self.capture_error, None
        text = (str(detail) if isinstance(detail, Message)
                else tr("capture.message", error=detail))
        self._message = text.splitlines()[0]
        if self.isVisible():
            popup.warn(self, tr("capture.title"), text)
        elif self.tray:
            self.tray.showMessage(tr("capture.title"), text, app_icon(), 6000)

    def _sound(self, name: str) -> None:
        if self.settings.sounds:
            play_sound(name)

    def _toggle_minibar(self, show: bool) -> None:
        self._set_setting("show_minibar", show)
        self._apply_comfort()

    def _apply_comfort(self) -> None:
        if self.settings.show_minibar and not self.minibar.isVisible():
            screen = QApplication.primaryScreen().availableGeometry()
            self.minibar.adjustSize()
            self.minibar.move(screen.center().x() - self.minibar.width() // 2, screen.top() + 8)
            self.minibar.show()
        elif not self.settings.show_minibar:
            self.minibar.hide()

    def show_window(self) -> None:
        self.showNormal()
        self.raise_()
        self.activateWindow()

    # ================================================================ tutoriel
    def start_tutorial(self, key: str = "bases") -> None:
        if self.tutorial:
            self.tutorial.end()
        if self._busy() or self.schedule or popup.is_open(self):
            self._message = Message("status.tutorial_blocked")
            return
        self._meta_changed()
        if not self.settings.tutorial_seen:
            self._set_setting("tutorial_seen", True)
        chapter = next(c for c in CHAPTERS if c.key == key)
        self.engine.training = True
        self.tutorial = Tutorial(self, chapter)
        self.tutorial.start()

    def complete_chapter(self, key: str) -> None:
        if key not in self.settings.tutorial_done:
            self._set_setting("tutorial_done", [*self.settings.tutorial_done, key])

    def tutorial_closed(self, tutorial) -> None:
        self.tutorial = None
        self.engine.training = False
        if tutorial.macro:
            self.history.pop(tutorial.macro.id, None)
        self.show_editor()
        previous = tutorial.previous
        self.current = previous if previous in self.macros else (self.macros[0] if self.macros else None)
        self._fill_library(self.current.id if self.current else None)
        self._show(self.current)
        self._message = Message("status.ready")
        self._tick()

    def _training_macro(self, macro) -> bool:
        return self.tutorial is not None and macro is self.tutorial.macro

    # ================================================================ pages
    def _editing(self) -> bool:
        return self.pages.currentWidget() is self.editor and not popup.is_open(self)

    def show_editor(self) -> None:
        self.pages.setCurrentWidget(self.editor)
        if self.settings_page:  # les modifications non enregistrées sont abandonnées
            self.settings_page.hide()
            self.settings_page.deleteLater()
            self.settings_page = None
        self.engine.hotkeys_enabled = True

    def open_guide(self) -> None:
        self.show_editor()
        self.guide_page.refresh(self.settings.hotkeys, self.settings.tutorial_done)
        self.pages.setCurrentWidget(self.guide_host)

    def open_settings(self) -> None:
        if self._busy():
            return
        self.show_editor()
        page = SettingsPage(self.settings, self.engine.backend.list_processes(), self._confirm_hotkeys)
        page.saved.connect(self._settings_saved)
        page.cancelled.connect(self.show_editor)
        page.capturing.connect(lambda on: setattr(self.engine, "hotkeys_enabled", not on))
        self.settings_page = page
        self.settings_slot.addWidget(page)
        self.pages.setCurrentWidget(self.settings_host)

    def _confirm_hotkeys(self, bindings: dict) -> bool:
        """Prévient avant de retirer le raccourci d'une macro."""
        if bindings == self.settings.hotkeys:
            return True
        hit = global_conflicts(bindings, self.macros)
        if not hit:
            return True
        lines = "\n".join(f"• {x.name} ({describe(x.hotkey)})" for x in hit[:8])
        if len(hit) > 8:
            lines += f"\n… (+{len(hit) - 8})"
        return popup.ask(self, tr("dlg.conflict_title"), tr("dlg.conflict_text", list=lines),
                         tr("dlg.conflict_yes"))

    def _settings_saved(self) -> None:
        try:
            self.settings.save(self.settings_path)
        except OSError as exc:
            self._error(tr("dlg.settings_not_saved"), exc)
        self.show_editor()
        self.engine.apply_settings()
        if i18n.language() != self.settings.language:
            self.retranslate()
        self.clicks_only.setChecked(not self.settings.record_moves)
        self.minibar_check.setChecked(self.settings.show_minibar)
        self._apply_comfort()
        self._drop_duplicate_hotkeys()
        self._message = Message("status.settings_saved")
        self.reload()

    # ================================================================ bibliothèque
    def reload(self, select: str | None = None) -> None:
        select = select or (self.current.id if self.current else None)
        self.macros = self.store.load_all()
        self.engine.apply_library(self.macros)
        macro = self._find(select) or (self.macros[0] if self.macros else None)
        self._fill_library(macro.id if macro else None)
        self._show(macro)
        if self.store.errors:
            self._message = Message("status.files_to_check", count=len(self.store.errors),
                                    error=self.store.errors[0])

    def _find(self, macro_id) -> m.Macro | None:
        return next((x for x in self.macros if x.id == macro_id), None)

    def _fill_library(self, current: str | None = None) -> None:
        current = current or (self.current.id if self.current else None)
        extra = [self.tutorial.macro] if self.tutorial and self.tutorial.macro else []
        self.list.fill(extra + self.macros, current, self.search.text(), self.settings.sort_recent)

    def _select(self, macro_id: str) -> None:
        if self.tutorial:
            return
        self.show_editor()
        macro = self._find(macro_id)
        if macro and macro is not self.current:
            self._meta_changed()
            self._show(macro)
            self.settings.last_macro = macro.id

    def _library_menu(self, point) -> None:
        item = self.list.itemAt(point)
        if not item or not item.data(0, Qt.UserRole) or self._busy():
            return
        self._select(item.data(0, Qt.UserRole))
        self._fill_library()
        menu = QMenu(self)
        favorite = tr("menu.favorite_remove" if self.current.favorite else "menu.favorite_add")
        for label, slot in ((tr("menu.play"), self.play), (favorite, self.toggle_favorite),
                            (tr("main.set_folder"), self.set_folder), (tr("main.hotkey"), self.set_hotkey),
                            (tr("main.duplicate"), self.duplicate_macro), (tr("main.export"), self.export_macro),
                            (tr("main.delete"), self.delete_macro)):
            menu.addAction(label).triggered.connect(lambda _=False, f=slot: f())
        menu.exec(self.list.viewport().mapToGlobal(point))

    def _show(self, macro: m.Macro | None) -> None:
        self.current = macro
        self._loading = True
        self.name.setText(macro.name if macro else "")
        self.description.setText(macro.description if macro else "")
        if macro:
            self.mode.setCurrentIndex(int(macro.repeat_forever))
            self.count.setValue(macro.repeat_count)
            self.speed.setValue(macro.speed)
            self.gap.setValue(macro.repeat_delay_ms)
        self.star.setText("★" if macro and macro.favorite else "☆")
        self.hotkey_button.setText(describe(macro.hotkey) if macro and macro.hotkey else tr("main.hotkey"))
        self._loading = False
        self._refresh_actions()
        self._update_controls()

    def _refresh_actions(self) -> None:
        macro = self.current
        self.model.set_actions(macro.actions if macro else [])
        total = macro.duration_ms() if macro else 0
        speed = macro.speed if macro else 1
        text = tr("list.duration", time=m.format_ms(total))
        hidden = len(self.model.actions) - len(self.model.rows)
        if hidden:
            text = tr("list.hidden", count=hidden, text=text)
        if speed != 1:
            text += tr("list.at_speed", time=m.format_ms(round(total / speed)), speed=f"{speed:g}")
        self.duration.setText(text)
        keys = {name: describe(b) for name, b in self.settings.hotkeys.items()}
        self.guide.setText(tr("list.empty" if macro else "list.none", **keys))
        self.stack.setCurrentWidget(self.table if macro and macro.actions else self.guide)

    def _save(self, macro: m.Macro) -> bool:
        if self._training_macro(macro):
            return True  # reste en mémoire
        try:
            self.store.save(macro)
            return True
        except OSError as exc:
            self._error(tr("dlg.cannot_save"), exc)
            return False

    def _error(self, title: str, exc) -> None:
        self._message = f"{title} : {exc}"
        popup.warn(self, title, str(exc))
        log.error("%s : %s", title, exc)

    def _meta_changed(self, *_) -> None:
        macro = self.current
        if self._loading or not macro:
            return
        new = (self.name.text().strip() or tr("macro.unnamed"), self.description.text(),
               self.mode.currentIndex() == 1, self.count.value(),
               round(self.speed.value(), 2), self.gap.value())
        old = (macro.name, macro.description, macro.repeat_forever, macro.repeat_count,
               macro.speed, macro.repeat_delay_ms)
        if new == old:
            return
        renamed = new[:2] != old[:2]
        (macro.name, macro.description, macro.repeat_forever, macro.repeat_count,
         macro.speed, macro.repeat_delay_ms) = new
        self._save(macro)
        if renamed:
            self._fill_library()
        self._refresh_actions()
        self._update_controls()

    def _ask(self, dialog) -> bool:
        """Ouvre un dialogue en suspendant les raccourcis (hors arrêt)."""
        self.engine.hotkeys_enabled = False
        try:
            return popup.run(self, dialog)
        finally:
            self.engine.hotkeys_enabled = True

    def new_macro(self) -> None:
        if self.tutorial:
            self.tutorial.create_macro()
            return
        if self._busy():
            return
        self.show_editor()
        folder = self.current.folder if self.current else ""
        macro = m.Macro(name=f"Macro {len(self.macros) + 1}", folder=folder)
        if self._save(macro):
            self.search.clear()
            self.reload(macro.id)
            self.name.setFocus()
            self.name.selectAll()

    def toggle_favorite(self) -> None:
        if self.current and not self._busy():
            self.current.favorite = not self.current.favorite
            self._save(self.current)
            self._fill_library()
            self._show(self.current)

    def set_folder(self) -> None:
        if not self.current or self._busy():
            return
        folders = sorted({x.folder for x in self.macros if x.folder})
        choices = [""] + folders
        text, ok = popup.get_folder(self, choices, self.current.folder)
        if ok:
            self.current.folder = text.strip()[:60]
            self._save(self.current)
            self._fill_library()

    def set_hotkey(self) -> None:
        if not self.current or self._busy() or self.tutorial:
            return
        dialog = HotkeyDialog(self, self.current.name, self.current.hotkey)
        if not self._ask(dialog):
            return
        binding = dialog.result_binding()
        if binding:
            problem = macro_hotkey_error(binding, self.settings.hotkeys, self.macros, self.current.id)
            if problem:
                popup.warn(self, tr("dlg.hotkey_refused"), problem)
                return
        self.current.hotkey = binding
        self._save(self.current)
        self.engine.apply_library(self.macros)
        self._fill_library()
        self._show(self.current)

    def duplicate_macro(self) -> None:
        if self.current and not self._busy() and not self.tutorial:
            try:
                copy_ = self.store.duplicate(self.current)
                copy_.hotkey = None  # un raccourci ne peut servir qu'à une macro
                self.store.save(copy_)
                self.reload(copy_.id)
            except OSError as exc:
                self._error(tr("dlg.cannot_duplicate"), exc)

    def delete_macro(self) -> None:
        if not self.current or self._busy() or self.tutorial:
            return
        users = [x.name for x in self.macros
                 if any(a.type == m.RUN_MACRO and a.macro_id == self.current.id for a in x.actions)]
        note = tr("dlg.used_by", names=", ".join(users[:5])) if users else ""
        if popup.ask(self, tr("dlg.delete_title"), tr("dlg.delete_text", name=self.current.name, note=note),
                     tr("main.delete")):
            try:
                self.store.delete(self.current.id)
            except OSError as exc:
                self._error(tr("dlg.cannot_delete"), exc)
            self.current = None
            self.reload()

    def export_macro(self) -> None:
        if not self.current or self.tutorial:
            return
        safe = re.sub(r"[^\w .-]", "_", self.current.name).strip() or "macro"
        path = popup.pick_file(self, tr("dlg.export"), tr("filter.macro"), f"{safe}.json")
        if path:
            try:
                self.store.export(self.current, Path(path))
                self._message = Message("status.exported")
            except OSError as exc:
                self._error(tr("dlg.cannot_export"), exc)

    def import_macro(self) -> None:
        if self._busy():
            return
        path = popup.pick_file(self, tr("dlg.import"), tr("filter.macro"))
        if path:
            try:
                macro = self.store.import_file(Path(path))
                if macro.hotkey:  # un fichier reçu ne doit pas s'attribuer une touche
                    macro.hotkey = None
                    self.store.save(macro)
                self.reload(macro.id)
                self._message = Message("status.imported")
            except (OSError, m.MacroError) as exc:
                self._error(tr("dlg.cannot_import"), exc)

    def backup(self) -> None:
        if self._busy():
            return
        name = f"macros-{time.strftime('%Y-%m-%d')}.zip"
        path = popup.pick_file(self, tr("dlg.backup"), tr("filter.archive"), name)
        if path:
            try:
                self._message = Message("status.backed_up", count=self.store.backup(Path(path)))
            except OSError as exc:
                self._error(tr("dlg.cannot_save"), exc)

    def restore(self) -> None:
        if self._busy():
            return
        path = popup.pick_file(self, tr("dlg.restore"), tr("filter.archive"))
        if path:
            try:
                added, same = self.store.restore(Path(path))
                self._drop_duplicate_hotkeys()
                self.reload()
                self._message = Message("status.restored", added=added, same=same)
            except (OSError, m.MacroError) as exc:
                self._error(tr("dlg.cannot_restore"), exc)

    def _drop_duplicate_hotkeys(self) -> None:
        kept: list = []
        for macro in self.store.load_all():
            if macro.hotkey and macro_hotkey_error(macro.hotkey, self.settings.hotkeys, kept, macro.id):
                macro.hotkey = None
                self.store.save(macro)
            kept.append(macro)

    def open_trash(self) -> None:
        if self._busy():
            return
        dialog = TrashDialog(self, self.store.trash_list())
        if self._ask(dialog) and dialog.chosen():
            try:
                for macro_id in dialog.chosen():
                    self.store.restore_from_trash(macro_id)
                self._drop_duplicate_hotkeys()
                self.reload(dialog.chosen()[0])
            except (OSError, m.MacroError) as exc:
                self._error(tr("dlg.cannot_restore"), exc)

    # ================================================================ édition
    def _selected(self) -> list[int]:
        return sorted(self.model.rows[i.row()] for i in self.table.selectionModel().selectedRows())

    def _stacks(self) -> tuple:
        return self.history.setdefault(self.current.id, ([], []))

    def _edit(self, change) -> None:
        """Applique une modification à la liste d'actions, avec annulation et sauvegarde."""
        macro = self.current
        if not macro or self._busy():
            return
        before = [copy.copy(a) for a in macro.actions]
        change(macro.actions)
        undo, redo = self._stacks()
        undo.append(before)
        del undo[:-UNDO_LIMIT]
        redo.clear()
        self._commit()

    def _commit(self) -> None:
        self._save(self.current)
        self._refresh_actions()
        self._update_controls()

    def _travel(self, back: bool) -> None:
        if not self.current or self._busy():
            return
        undo, redo = self._stacks()
        source, target = (undo, redo) if back else (redo, undo)
        if source:
            target.append(self.current.actions)
            self.current.actions = source.pop()
            self._commit()

    def undo_edit(self) -> None:
        self._travel(True)

    def redo_edit(self) -> None:
        self._travel(False)

    def _delay_edited(self, index: int, delay: int) -> None:
        # Différé : le modèle ne doit pas être réinitialisé pendant que Qt l'édite.
        QTimer.singleShot(0, lambda: self._edit(lambda a: setattr(a[index], "delay", delay)))

    def _ask_action(self, action=None, title="") -> m.Action | None:
        others = [x for x in self.macros if x.id != self.current.id]
        dialog = ActionDialog(self, action, self.engine.backend, others, title)
        return dialog.result_action() if self._ask(dialog) else None

    def _insertion_point(self) -> int:
        selected = self._selected()
        return selected[-1] + 1 if selected else len(self.current.actions)

    def add_action(self) -> None:
        if not self.current or self._busy():
            return
        at = self._insertion_point()
        new = self._ask_action()
        if new:
            self._edit(lambda actions: actions.insert(at, new))

    def edit_action(self) -> None:
        selected = self._selected()
        if not selected or self._busy():
            return
        index = selected[0]
        new = self._ask_action(self.current.actions[index])
        if new:
            self._edit(lambda actions: actions.__setitem__(index, new))

    def add_color_wait(self) -> None:
        selected = self._selected()
        if not selected or self._busy():
            return
        index = selected[0]
        click = self.current.actions[index]
        preset = m.Action(m.WAIT_COLOR, delay=0, x=click.x, y=click.y)
        new = self._ask_action(preset, tr("act.color_title"))
        if new:
            self._edit(lambda actions: actions.insert(index, new))

    def delete_actions(self) -> None:
        selected = set(self._selected())
        if selected:
            def change(actions):
                actions[:] = [a for i, a in enumerate(actions) if i not in selected]
            self._edit(change)

    def copy_actions(self) -> None:
        if self.current:
            self.clipboard = [copy.copy(self.current.actions[i]) for i in self._selected()]

    def cut_actions(self) -> None:
        self.copy_actions()
        self.delete_actions()

    def paste_actions(self) -> None:
        if self.current and self.clipboard:
            at, items = self._insertion_point(), [copy.copy(a) for a in self.clipboard]
            self._edit(lambda actions: actions.__setitem__(slice(at, at), items))

    def duplicate_actions(self) -> None:
        selected = self._selected()
        if selected:
            at, items = selected[-1] + 1, [copy.copy(self.current.actions[i]) for i in selected]
            self._edit(lambda actions: actions.__setitem__(slice(at, at), items))

    def set_delays(self) -> None:
        selected = self._selected()
        if not selected:
            return
        delay, ok = popup.get_int(self, tr("dlg.delay_title"), tr("dlg.delay_label", count=len(selected)),
                                  self.current.actions[selected[0]].delay, 0, m.MAX_DELAY_MS)
        if ok:
            def change(actions):
                for i in selected:
                    actions[i].delay = delay
            self._edit(change)

    def wrap_loop(self) -> None:
        selected = self._selected()
        if not selected or self._busy():
            self._message = Message("status.select_lines")
            return
        first, last = selected[0], selected[-1]
        kinds = [a.type for a in self.current.actions[first:last + 1]]
        depth = 0
        for kind in kinds:
            depth += (kind == m.LOOP_START) - (kind == m.LOOP_END)
            if depth < 0:
                break
        if depth != 0:
            self._message = Message("status.cuts_loop")
            return
        times, ok = popup.get_int(self, tr("dlg.repeat_title"), tr("dlg.repeat_label"), 2, 2, 1_000_000)
        if ok:
            def change(actions):
                actions.insert(last + 1, m.Action(m.LOOP_END))
                actions.insert(first, m.Action(m.LOOP_START, times=times))
            self._edit(change)

    def accelerate(self) -> None:
        if not self.current or not self.current.actions or self._busy():
            return
        s = self.settings
        dialog = AccelerateDialog(self, s.accel_repeat_ms, s.accel_change_ms)
        if self._ask(dialog):
            repeat_ms, change_ms = dialog.repeat.value(), dialog.change.value()
            self._set_setting("accel_repeat_ms", repeat_ms)
            self._set_setting("accel_change_ms", change_ms)

            def change(actions):
                actions[:] = m.accelerate(actions, repeat_ms, change_ms)
            self._edit(change)

    def move_action(self, step: int) -> None:
        """Échange avec la ligne visible voisine."""
        selected = self._selected()
        if len(selected) != 1:
            self._message = Message("status.select_one")
            return
        row = self.model.rows.index(selected[0]) + step
        if 0 <= row < len(self.model.rows):
            i, j = selected[0], self.model.rows[row]

            def change(actions):
                actions[i], actions[j] = actions[j], actions[i]
            self._edit(change)
            self.table.selectRow(row)

    def _table_menu(self, point) -> None:
        row = self.table.rowAt(point.y())
        if row < 0 or self._busy():
            return
        if not self.table.selectionModel().isRowSelected(row):
            self.table.selectRow(row)
        action = self.current.actions[self.model.rows[row]]
        menu = QMenu(self)
        entries = [(tr("menu.edit"), self.edit_action), (tr("menu.delay"), self.set_delays)]
        if action.type in (m.CLICK, m.MOUSE_DOWN):
            entries.append((tr("menu.color_before"), self.add_color_wait))
        entries += [(tr("menu.repeat"), self.wrap_loop), (tr("menu.record_after"), self.record_insert),
                    (tr("menu.copy"), self.copy_actions), (tr("menu.cut"), self.cut_actions),
                    (tr("menu.paste"), self.paste_actions), (tr("main.duplicate"), self.duplicate_actions),
                    (tr("menu.up"), lambda: self.move_action(-1)), (tr("menu.down"), lambda: self.move_action(1)),
                    (tr("main.delete"), self.delete_actions)]
        for label, slot in entries:
            menu.addAction(label).triggered.connect(lambda _=False, f=slot: f())
        menu.exec(self.table.viewport().mapToGlobal(point))

    def _toggle_moves(self, hidden: bool) -> None:
        self._set_setting("hide_moves", hidden)
        self.model.hide_moves = hidden
        self._refresh_actions()

    # ================================================================ enregistrement / lecture
    def _busy(self) -> bool:
        return (self.countdown is not None or self.engine.recorder.state != rec.IDLE
                or self.engine.player.running)

    def on_request(self, action: str) -> None:
        if self.tutorial:
            self.tutorial.request(action)
            return
        if action != "stop" and popup.is_open(self):
            return  # pas de lecture ni d'enregistrement derrière une boîte de dialogue
        if self.pages.currentWidget() is self.settings_host and action != "stop":
            return
        if action == "color":
            self._message = Message("status.color_added")
            self._sound("mark")
        elif action.startswith("macro:"):
            self.play_macro(self._find(action[6:]))
        else:
            {"record": self.toggle_record, "play": self.play,
             "pause": self.pause, "stop": self.stop}[action]()

    def _after_countdown(self, seconds: int, action) -> None:
        if seconds <= 0:
            action()
            return
        self.countdown = [seconds, action]
        self._sound("tick")
        self.countdown_timer.start(1000)
        self._update_controls()

    def _count(self) -> None:
        if not self.countdown:
            self.countdown_timer.stop()
            return
        self.countdown[0] -= 1
        if self.countdown[0] > 0:
            self._sound("tick")
            self._tick()
            return
        action = self.countdown[1]
        self._cancel_countdown()
        action()

    def _cancel_countdown(self) -> None:
        self.countdown = None
        self.countdown_timer.stop()
        self._update_controls()

    def toggle_record(self) -> None:
        if self.tutorial:
            self.tutorial.request("record")
            return
        if self.countdown is not None:
            self._cancel_countdown()
            return
        if self.engine.recorder.state != rec.IDLE:
            self.finish_recording()
            return
        if self.engine.player.running or popup.is_open(self):
            return
        self.show_editor()
        if not self.current:
            self.new_macro()
        macro = self.current
        if not macro:
            return
        if macro.actions and self.isActiveWindow():
            if not popup.ask(self, tr("dlg.rerecord_title"), tr("dlg.rerecord_text", name=macro.name),
                             tr("dlg.replace")):
                return
        elif macro.actions:
            # Lancé par raccourci depuis un autre programme : on n'écrase jamais.
            new = m.Macro(name=f"Macro {len(self.macros) + 1}", folder=macro.folder)
            if not self._save(new):
                return
            self.reload(new.id)
        self.insert_at = None
        self._after_countdown(self.settings.record_delay_s, self._start_recording)

    def record_insert(self) -> None:
        if not self.current or self._busy() or self.tutorial:
            return
        self.insert_at = self._insertion_point()
        self._after_countdown(self.settings.record_delay_s, self._start_recording)

    def _start_recording(self) -> None:
        if self.current and self.engine.start_recording():
            self.recording_into = self.current
            self._message = Message("status.recording")
            self._sound("start")
            self._update_controls()

    def finish_recording(self) -> None:
        actions = self.engine.stop_recording()
        macro, self.recording_into = self.recording_into, None
        at, self.insert_at = self.insert_at, None
        self._sound("stop")
        if macro and actions:
            undo, redo = self.history.setdefault(macro.id, ([], []))
            undo.append(macro.actions)
            redo.clear()
            if at is None:
                macro.actions, macro.window = actions, self.engine.window
                macro.window_process = self.engine.window_process
            else:
                macro.actions = macro.actions[:at] + actions + macro.actions[at:]
            if self._save(macro):
                self.recovery_path.unlink(missing_ok=True)
                self._message = Message("status.recorded", count=len(actions))
        else:
            self.recovery_path.unlink(missing_ok=True)
            self._message = Message("status.nothing_recorded")
        self._refresh_actions()
        self._update_controls()

    def play(self) -> None:
        if self.tutorial:
            self.tutorial.request("play")
            return
        if self.countdown is None:
            self.play_macro(self.current)

    def play_macro(self, macro: m.Macro | None) -> None:
        if self._busy() or popup.is_open(self) or not macro or not macro.actions:
            return
        self.show_editor()
        self._meta_changed()
        clicked_here = self.isActiveWindow()
        macro_id = macro.id

        def start() -> None:
            chosen = self._find(macro_id)
            if not chosen:
                return
            library = {x.id: x for x in self.macros}
            if clicked_here and self.settings.use_target:
                self.engine.backend.activate_target()
            if self.engine.play(chosen, library):
                self.playing_name = chosen.name
                chosen.last_used = time.time()
                self._save(chosen)
                self._sound("start")
            self._update_controls()

        self._after_countdown(self.settings.start_delay_s, start)

    def schedule_play(self) -> None:
        if self.schedule:
            self.schedule = None
            self._message = Message("status.schedule_cancelled")
            self._update_controls()
            return
        if not self.current or not self.current.actions or self._busy():
            return
        dialog = ScheduleDialog(self, self.current.name)
        if self._ask(dialog):
            self.schedule = (time.time() + dialog.seconds(), self.current.id)
            self._update_controls()

    def _check_schedule(self) -> None:
        if not self.schedule or time.time() < self.schedule[0]:
            return
        when, macro_id = self.schedule
        self.schedule = None
        if time.time() - when > 60:
            self._message = Message("status.schedule_sleep")
        elif self._busy() or popup.is_open(self):
            self._message = Message("status.schedule_busy")
        else:
            self.play_macro(self._find(macro_id))
        self._update_controls()

    def pause(self) -> None:
        self.engine.toggle_pause()
        self._update_controls()

    def stop(self) -> None:
        if self.tutorial:
            self.tutorial.request("stop")
            return
        if self.countdown is not None:
            self._cancel_countdown()
        if self.schedule:
            self.schedule = None
            self._message = Message("status.schedule_cancelled")
        self.engine.player.stop()
        if self.engine.recorder.state != rec.IDLE:
            self.finish_recording()
        self._update_controls()

    def on_player_state(self, state: str, reason) -> None:
        if state == pl.IDLE:
            self._message = reason
            key = getattr(reason, "key", "")  # état interne, indépendant de la langue
            self._sound("done" if key == "player.finished" else "stop")
            if self.tray and not self.isVisible() and key != "player.stopped":
                self.tray.showMessage("Macro Recorder", f"{self.playing_name} : {reason}", app_icon(), 4000)
        self._update_controls()

    def _update_controls(self) -> None:
        recording = self.engine.recorder.state != rec.IDLE
        playing = self.engine.player.running and self.engine.player.state != pl.IDLE
        counting = self.countdown is not None
        if self.tutorial:
            recording = self.tutorial.recorder.state != rec.IDLE
            playing = self.tutorial.playing
        busy = recording or playing or counting
        has = self.current is not None
        keys = {a: describe(b) for a, b in self.settings.hotkeys.items()}
        record = tr("main.finish" if recording else "main.record")
        self.record_button.setText(f"{record}  ({keys['record']})")
        self.play_button.setText(f"{tr('main.play')}  ({keys['play']})")
        self.pause_button.setText(f"{tr('main.pause')}  ({keys['pause']})")
        self.stop_button.setText(f"{tr('main.stop')}  ({keys['stop']})")
        self.record_button.setEnabled(not playing)
        self.play_button.setEnabled(not busy and has and bool(self.current.actions))
        self.pause_button.setEnabled(recording or playing)
        self.stop_button.setEnabled(busy or self.schedule is not None)
        for w in [self.star, self.name, self.hotkey_button, self.macro_menu, self.description,
                  self.mode, self.speed, self.gap, self.table, *self.edit_buttons]:
            w.setEnabled(has and not busy)
        self.count.setEnabled(has and not busy and self.mode.currentIndex() == 0)
        for w in (self.list, self.sort, self.search, self.new_button, self.library_menu,
                  self.settings_button, self.clicks_only):
            w.setEnabled(not busy)
        self.schedule_button.setText(tr("main.cancel_schedule" if self.schedule else "main.schedule"))
        self.schedule_button.setEnabled(bool(self.schedule) or (not busy and has))
        self.minibar.buttons["record"].setEnabled(not playing)
        self.minibar.buttons["play"].setEnabled(not busy and has and bool(self.current.actions))
        self.minibar.buttons["pause"].setEnabled(recording or playing)
        self.minibar.buttons["stop"].setEnabled(busy or self.schedule is not None)
        self._tick()

    def _status(self) -> tuple[str, str, bool]:
        """(couleur, texte, état au repos)."""
        recorder, player = self.engine.recorder, self.engine.player
        if self.tutorial:
            if self.tutorial.recorder.state != rec.IDLE:
                return RECORD_COLOR, tr("status.tutorial_recording"), False
            return ACCENT, tr("status.tutorial_playing" if self.tutorial.playing else "status.tutorial"), False
        if self.countdown is not None:
            return WAIT_TINT, tr("status.countdown", seconds=self.countdown[0]), False
        if recorder.state == rec.RECORDING:
            return RECORD_COLOR, tr("status.recording_count", count=len(recorder.actions)), False
        if recorder.state == rec.PAUSED:
            return WAIT_TINT, tr("status.recording_paused"), False
        if player.running and player.state != pl.IDLE:
            if player.state == pl.PAUSED:
                return WAIT_TINT, tr("status.playback_paused"), False
            if player.state == pl.WAITING_FOCUS:
                return WAIT_TINT, tr("status.waiting_target", process=self.settings.target_process), False
            index, repetition = self.progress
            return ACCENT, tr("status.progress", name=self.playing_name, pass_=repetition + 1,
                              index=index + 1), False
        if self.schedule:
            left = max(0, int(self.schedule[0] - time.time()))
            macro = self._find(self.schedule[1])
            clock = f"{left // 3600}:{left % 3600 // 60:02}:{left % 60:02}"
            return WAIT_TINT, tr("status.scheduled", name=macro.name if macro else "?", clock=clock), False
        return IDLE_TINT, str(self._message), True

    def _tick(self) -> None:
        self._check_schedule()
        color, text, idle = self._status()
        self.dot.setStyleSheet(f"color: {color};")
        if self.settings.use_target and idle:
            text = tr("status.target", text=text, process=self.settings.target_process)
        self.status.setText(text)
        self.status.setToolTip(text)
        self.minibar.show_status(color, text)
        if self.tray:
            self.tray.setToolTip(f"Macro Recorder : {text}"[:120])
        self.shortcuts.setText("   ".join(
            f"{describe(self.settings.hotkeys[a])} {action_label(a)}" for a in ("record", "play", "stop", "color")))
        if self.capture_error is not None:  # différé : un dialogue ne doit pas bloquer l'appelant
            QTimer.singleShot(0, self._show_capture_error)

    # ================================================================ récupération / fermeture
    def _save_recovery(self) -> None:
        macro = self.recording_into
        if self.engine.recorder.state == rec.IDLE or not macro:
            return
        partial = m.Macro(name=tr("macro.recovered_name", name=macro.name)[:120],
                          actions=rec.compact(self.engine.recorder.snapshot()),
                          window=self.engine.window, window_process=self.engine.window_process)
        try:
            atomic_write_json(self.recovery_path, partial.to_dict(), backup=False)
        except OSError as exc:
            self._message = Message("status.recovery_failed", error=exc)
            log.warning("%s", self._message)

    def offer_recovery(self) -> None:
        if not self.recovery_path.exists():
            return
        try:
            macro = m.Macro.from_dict(read_json(self.recovery_path))
        except m.MacroError:
            return
        if popup.ask(self, tr("dlg.recovery_title"), tr("dlg.recovery_text"), tr("dlg.recover")):
            if not self._save(macro):
                return
            self.reload(macro.id)
        self.recovery_path.unlink(missing_ok=True)

    def quit(self) -> None:
        self.quitting = True
        self.close()

    def closeEvent(self, event):
        if popup.is_open(self):  # fermer d'abord le dialogue, puis réessayer
            event.ignore()
            self.popups[-1].dialog.reject()
            QTimer.singleShot(0, self.close)
            return
        if self.tutorial:
            self.tutorial.end()
        if self.settings.close_to_tray and self.tray and not self.quitting:
            event.ignore()
            self.hide()
            self.tray.showMessage("Macro Recorder", tr("tray.still_running"), app_icon(), 3000)
            return
        if self.engine.recorder.state != rec.IDLE:
            self.finish_recording()
        self.countdown = self.schedule = None
        self.engine.player.stop()
        self.engine.player.join(2)  # laisse le temps de relâcher touches et boutons
        self._meta_changed()
        if self.current:
            self._set_setting("last_macro", self.current.id)
        self.minibar.close()
        if self.tray:
            self.tray.hide()
        event.accept()
        QApplication.quit()
