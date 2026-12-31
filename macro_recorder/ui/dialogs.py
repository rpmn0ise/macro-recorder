"""Boîtes de dialogue : saisie de touche, édition d'action, paramètres."""
from __future__ import annotations

import copy
import sys

from PySide6.QtCore import Qt, QTime, QTimer, Signal
from PySide6.QtWidgets import (QApplication, QBoxLayout, QCheckBox, QComboBox, QDialog, QDialogButtonBox,
                               QFormLayout, QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                               QPushButton, QScrollArea, QSpinBox, QTimeEdit, QVBoxLayout, QWidget)

from ..i18n import NAMES, tr
from ..core import model as m
from ..core.hotkeys import ACTIONS, MODIFIER_VKS, action_label, describe, key_label, single_letter
from ..core.settings import valid_hotkeys
from . import popup


class KeyButton(QPushButton):
    """Cliquer puis appuyer sur une touche."""

    capturing = Signal(bool)

    def __init__(self, binding: dict, with_mods: bool):
        super().__init__()
        self.binding, self.with_mods, self.listening = binding, with_mods, False
        self.clicked.connect(self._listen)
        self._show()

    def _show(self) -> None:
        if self.listening:
            self.setText(tr("keys.press"))
        elif self.binding.get("vk") or self.binding.get("scan"):
            self.setText(describe({"mods": self.binding.get("mods", []), "vk": self.binding["vk"],
                                   "name": self.binding["name"]}) if self.binding.get("vk")
                         else key_label(0, self.binding["name"]))
        else:
            self.setText(tr("keys.choose"))

    def _listen(self) -> None:
        self.listening = True
        self.capturing.emit(True)
        self.setFocus()
        self.grabKeyboard()
        self._show()

    def keyPressEvent(self, event):
        if not self.listening:
            super().keyPressEvent(event)
            return
        vk, scan = event.nativeVirtualKey(), event.nativeScanCode()
        if sys.platform != "win32":
            vk, scan = vk & 0xFF, scan & 0x1FF
        if not vk or (self.with_mods and vk in MODIFIER_VKS):
            return
        name = self._name(event, vk, scan)
        self.binding.update(vk=vk, name=name)
        if self.with_mods:
            pressed = event.modifiers()
            self.binding["mods"] = [n for n, flag in (
                ("ctrl", Qt.ControlModifier), ("alt", Qt.AltModifier),
                ("shift", Qt.ShiftModifier), ("win", Qt.MetaModifier)) if pressed & flag]
        else:
            self.binding.update(scan=scan & 0xFF, ext=bool(scan & 0x100))
        self._finish()

    def _finish(self) -> None:
        if self.listening:
            self.listening = False
            self.releaseKeyboard()
            self.capturing.emit(False)
            self._show()

    def focusOutEvent(self, event):
        self._finish()
        super().focusOutEvent(event)

    def hideEvent(self, event):
        self._finish()
        super().hideEvent(event)

    @staticmethod
    def _name(event, vk: int, scan: int) -> str:
        if sys.platform == "win32":
            from ..win.backend import key_name
            return key_name(vk, scan & 0xFF, bool(scan & 0x100))
        return event.text().upper().strip() or f"VK {vk}"


def _buttons(dialog: QDialog, layout) -> None:
    box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
    box.button(QDialogButtonBox.Cancel).setText(tr("common.cancel"))
    box.button(QDialogButtonBox.Ok).setText(tr("common.ok"))
    box.accepted.connect(dialog.accept)
    box.rejected.connect(dialog.reject)
    layout.addWidget(box)


def _spin(low: int, high: int, value: int, suffix: str = "") -> QSpinBox:
    spin = QSpinBox()
    spin.setRange(low, high)
    spin.setValue(value)
    spin.setSuffix(suffix)
    return spin


class ColorField(QWidget):
    """Code couleur + pipette : les fenêtres de l'outil deviennent invisibles pendant la lecture."""

    def __init__(self, color: int, backend, x_spin: QSpinBox, y_spin: QSpinBox):
        super().__init__()
        self.backend, self.x, self.y = backend, x_spin, y_spin
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        row = QHBoxLayout()
        self.swatch = QLabel()
        self.swatch.setFixedSize(28, 24)
        self.edit = QLineEdit(f"#{color:06X}", maxLength=7)
        self.edit.textChanged.connect(self._paint)
        row.addWidget(self.swatch)
        row.addWidget(self.edit)
        layout.addLayout(row)
        self.here = QPushButton(tr("color.read_here"))
        self.mouse = QPushButton(tr("color.read_mouse"))
        self.here.clicked.connect(lambda: self._start(False))
        self.mouse.clicked.connect(lambda: self._start(True))
        layout.addWidget(self.here)
        layout.addWidget(self.mouse)
        self._paint()

    def value(self) -> int | None:
        text = self.edit.text().strip().lstrip("#")
        try:
            return int(text, 16) if len(text) == 6 else None
        except ValueError:
            return None

    def _paint(self) -> None:
        color = self.value()
        fill = f"#{color:06X}" if color is not None else "transparent"
        self.swatch.setStyleSheet(f"background: {fill}; border: 1px solid #555A61;")

    def _start(self, from_mouse: bool) -> None:
        windows = [w for w in QApplication.topLevelWidgets() if w.isVisible()]
        for w in windows:
            w.setWindowOpacity(0.0)  # laisse voir l'écran sans fermer le dialogue
        QTimer.singleShot(3000, lambda: self._read(from_mouse, windows))

    def _read(self, from_mouse: bool, windows: list) -> None:
        try:
            x, y = self.backend.cursor_pos() if from_mouse else (self.x.value(), self.y.value())
            color = self.backend.pixel(x, y)
        finally:
            for w in windows:
                w.setWindowOpacity(1.0)
        QApplication.beep()
        if color is None:
            popup.warn(self, tr("color.picker"), tr("color.unreadable"))
            return
        self.x.setValue(x)
        self.y.setValue(y)
        self.edit.setText(f"#{color:06X}")


class ActionDialog(QDialog):
    TYPES = (m.CLICK, m.KEY_TAP, m.WAIT, m.WAIT_COLOR, m.RUN_MACRO, m.LOOP_START, m.LOOP_END,
             m.MOVE, m.SCROLL, m.MOUSE_DOWN, m.MOUSE_UP, m.KEY_DOWN, m.KEY_UP, m.MOVE_REL)

    def __init__(self, parent, action: m.Action | None = None, backend=None, macros=(), title=""):
        super().__init__(parent)
        self.setWindowTitle(title or tr("act.edit_title" if action else "act.add_title"))
        self.setMinimumWidth(380)
        a = copy.copy(action) if action else m.Action(m.CLICK, delay=500, hold=50)
        layout = QVBoxLayout(self)
        self.form = form = QFormLayout()
        layout.addLayout(form)
        self.type = QComboBox()
        for value in self.TYPES:
            self.type.addItem(tr(f"type.{value}"), value)
        self.type.setCurrentIndex(self.type.findData(a.type))
        self.button = QComboBox()
        for value in m.BUTTONS:
            self.button.addItem(tr(f"button.title.{value}"), value)
        self.button.setCurrentIndex(m.BUTTONS.index(a.button))
        key_name = a.name if a.type in m.KEY_TYPES else ""
        self.key = KeyButton({"vk": a.vk, "scan": a.scan, "ext": a.ext, "name": key_name}, False)
        self.macro = QComboBox()
        for macro in macros:
            self.macro.addItem(macro.name, macro.id)
        self.macro.setCurrentIndex(max(0, self.macro.findData(a.macro_id)))
        x, y = _spin(-100_000, 100_000, a.x), _spin(-100_000, 100_000, a.y)
        self.color = ColorField(a.color, backend, x, y)
        self.keep = QCheckBox(tr("act.keep"))
        self.keep.setChecked(a.keep_going)
        self.fields = {
            "delay": _spin(0, m.MAX_DELAY_MS, a.delay, " ms"),
            "button": self.button, "name": self.key, "macro_id": self.macro,
            "x": x, "y": y,
            "dx": _spin(-100_000, 100_000, a.dx), "dy": _spin(-100_000, 100_000, a.dy),
            "hold": _spin(0, m.MAX_DELAY_MS, a.hold, " ms"),
            "amount": _spin(-1000, 1000, int(a.amount / 120), tr("act.notches")),
            "color": self.color,
            "tolerance": _spin(0, 255, a.tolerance),
            "timeout": _spin(0, 86_400, a.timeout // 1000, " s"),
            "keep_going": self.keep,
            "times": _spin(1, 1_000_000, a.times, " ×"),
        }
        form.addRow(tr("field.type"), self.type)
        for key, widget in self.fields.items():
            form.addRow("" if key == "keep_going" else tr(f"field.{key}"), widget)
        self.original = a
        self.type.currentIndexChanged.connect(self._refresh)
        _buttons(self, layout)
        self._refresh()

    def _refresh(self) -> None:
        kind = self.type.currentData()
        visible = set(m.Action(kind).fields()) | {"delay"}
        if kind == m.RUN_MACRO:
            visible.discard("name")
        for key, widget in self.fields.items():
            self.form.setRowVisible(widget, key in visible)
        self.adjustSize()

    def result_action(self) -> m.Action:
        a = copy.copy(self.original)
        a.type = self.type.currentData()
        a.delay = self.fields["delay"].value()
        a.button = self.button.currentData()
        for key in ("x", "y", "dx", "dy", "tolerance", "times"):
            setattr(a, key, self.fields[key].value())
        a.hold = self.fields["hold"].value() if "hold" in a.fields() else 0
        a.amount = self.fields["amount"].value() * 120
        a.color = self.color.value() or 0
        a.timeout = self.fields["timeout"].value() * 1000
        a.keep_going = self.keep.isChecked()
        if a.type == m.RUN_MACRO:
            a.macro_id, a.name = self.macro.currentData(), self.macro.currentText()
        else:
            k = self.key.binding
            a.vk, a.scan, a.ext, a.name = k["vk"], k["scan"], k["ext"], k["name"]
        return a

    def accept(self):
        kind = self.type.currentData()
        problem = ""
        if kind in m.KEY_TYPES and not (self.key.binding["vk"] or self.key.binding["scan"]):
            problem = tr("act.need_key")
        elif kind == m.WAIT_COLOR and self.color.value() is None:
            problem = tr("act.need_color")
        elif kind == m.RUN_MACRO and self.macro.currentData() is None:
            problem = tr("act.need_macro")
        if problem:
            popup.warn(self, tr("act.incomplete"), problem)
            return
        super().accept()


class SettingsPage(QWidget):
    """Page des paramètres, dans la fenêtre principale."""

    saved = Signal()
    cancelled = Signal()
    capturing = Signal(bool)

    def __init__(self, settings, processes=(), confirm=lambda bindings: True):
        super().__init__()
        self.settings, self.confirm = settings, confirm
        self.bindings = copy.deepcopy(settings.hotkeys)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(14)
        scroll = QScrollArea(widgetResizable=True, frameShape=QFrame.NoFrame)
        outer.addWidget(scroll, 1)
        content = QWidget()
        scroll.setWidget(content)
        columns = self.columns = QBoxLayout(QBoxLayout.LeftToRight, content)
        columns.setContentsMargins(0, 0, 0, 0)
        columns.setSpacing(18)
        sides = [QVBoxLayout(), QVBoxLayout()]
        for side in sides:
            side.setSpacing(18)
            columns.addLayout(side, 1)

        def card(column: int, title: str) -> QFormLayout:
            frame = QFrame(objectName="card")
            box = QVBoxLayout(frame)
            box.setContentsMargins(20, 16, 20, 20)
            box.setSpacing(12)
            box.addWidget(QLabel(title, objectName="cardTitle"))
            form = QFormLayout()
            form.setVerticalSpacing(12)
            form.setHorizontalSpacing(16)
            form.setRowWrapPolicy(QFormLayout.WrapLongRows)
            box.addLayout(form)
            sides[column].addWidget(frame)
            return form

        def check(text: str, value: bool) -> QCheckBox:
            box = QCheckBox(text)
            box.setChecked(value)
            return box

        keys = card(0, tr("set.hotkeys"))
        for action in ACTIONS:
            button = KeyButton(self.bindings[action], True)
            button.capturing.connect(self.capturing)
            keys.addRow(action_label(action), button)
        record = card(1, tr("set.recording"))
        self.moves = check(tr("set.moves"), settings.record_moves)
        self.interval = _spin(5, 100, settings.move_interval_ms, " ms")
        self.camera = QComboBox()
        for value, label in (("never", tr("set.camera_never")),
                             ("right_button", tr("set.camera_right")),
                             ("always", tr("set.camera_always"))):
            self.camera.addItem(label, value)
        self.camera.setCurrentIndex(self.camera.findData(settings.camera_mode))
        self.alt_tab = check(tr("set.alt_tab"), settings.ignore_alt_tab)
        self.record_delay = _spin(0, 30, settings.record_delay_s, " s")
        record.addRow(self.moves)
        record.addRow(tr("set.precision"), self.interval)
        record.addRow(tr("set.camera"), self.camera)
        record.addRow(self.alt_tab)
        record.addRow(tr("set.countdown"), self.record_delay)

        playback = card(1, tr("set.playback"))
        self.delay = _spin(0, 30, settings.start_delay_s, " s")
        self.use_target = check(tr("set.use_target"), settings.use_target)
        self.target = QComboBox()
        self.target.setEditable(True)
        self.target.addItems(list(processes))
        self.target.setCurrentText(settings.target_process)
        self.target.lineEdit().setPlaceholderText(tr("set.target_placeholder"))
        self.focus = check(tr("set.focus"), settings.require_focus)
        self.relative = check(tr("set.relative"), settings.window_relative)
        playback.addRow(tr("set.countdown"), self.delay)
        playback.addRow(self.use_target)
        playback.addRow(tr("set.target"), self.target)
        playback.addRow(self.focus)
        playback.addRow(self.relative)
        for widget in (self.target, self.focus, self.relative):
            widget.setEnabled(settings.use_target)
            self.use_target.toggled.connect(widget.setEnabled)

        comfort = card(0, tr("set.comfort"))
        self.sounds = check(tr("set.sounds"), settings.sounds)
        self.minibar = check(tr("set.minibar"), settings.show_minibar)
        self.tray = check(tr("set.tray"), settings.close_to_tray)
        for widget in (self.sounds, self.minibar, self.tray):
            comfort.addRow(widget)
        self.language = QComboBox()
        for code, name in NAMES.items():
            self.language.addItem(name, code)
        self.language.setCurrentIndex(self.language.findData(settings.language))
        comfort.addRow(tr("set.language"), self.language)
        for side in sides:
            side.addStretch()
        row = QHBoxLayout()
        row.addStretch()
        cancel = QPushButton(tr("common.cancel"))
        cancel.clicked.connect(lambda _=False: self.cancelled.emit())
        apply = QPushButton(tr("set.save"), objectName="accent")
        apply.clicked.connect(lambda _=False: self.apply())
        row.addWidget(cancel)
        row.addWidget(apply)
        outer.addLayout(row)

    def resizeEvent(self, event):
        super().resizeEvent(event)  # une seule colonne quand la place manque
        self.columns.setDirection(QBoxLayout.TopToBottom if self.width() < 760 else QBoxLayout.LeftToRight)

    def apply(self):
        if self.use_target.isChecked() and not self.target.currentText().strip():
            popup.warn(self, tr("set.target"), tr("set.need_target"))
            return
        if any(single_letter(b) for b in self.bindings.values()):
            popup.warn(self, tr("set.hotkeys"), tr("hotkey.single_letter"))
            return
        if not valid_hotkeys(self.bindings):
            popup.warn(self, tr("set.hotkeys"), tr("hotkey.distinct"))
            return
        if not self.confirm(self.bindings):
            return
        s = self.settings
        s.hotkeys = self.bindings
        s.record_moves = self.moves.isChecked()
        s.move_interval_ms = self.interval.value()
        s.camera_mode = self.camera.currentData()
        s.require_focus = self.focus.isChecked()
        s.window_relative = self.relative.isChecked()
        s.target_process = self.target.currentText().strip()
        s.use_target = self.use_target.isChecked()
        s.ignore_alt_tab = self.alt_tab.isChecked()
        s.start_delay_s = self.delay.value()
        s.record_delay_s = self.record_delay.value()
        s.sounds = self.sounds.isChecked()
        s.show_minibar = self.minibar.isChecked()
        s.close_to_tray = self.tray.isChecked()
        s.language = self.language.currentData()
        self.saved.emit()


class HotkeyDialog(QDialog):
    def __init__(self, parent, name: str, binding: dict | None):
        super().__init__(parent)
        self.setWindowTitle(tr("hk.title"))
        self.setMinimumWidth(360)
        self.binding = copy.deepcopy(binding) if binding else {"vk": 0, "mods": [], "name": ""}
        self.removed = False
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(tr("hk.run", name=name)))
        layout.addWidget(KeyButton(self.binding, True))
        remove = QPushButton(tr("hk.remove"))
        remove.clicked.connect(self._remove)
        layout.addWidget(remove)
        _buttons(self, layout)

    def _remove(self) -> None:
        self.removed = True
        self.accept()

    def result_binding(self) -> dict | None:
        return None if self.removed or not self.binding["vk"] else self.binding


class AccelerateDialog(QDialog):
    def __init__(self, parent, repeat_ms: int, change_ms: int):
        super().__init__(parent)
        self.setWindowTitle(tr("acc.title"))
        layout = QVBoxLayout(self)
        note = QLabel(tr("acc.note"))
        layout.addWidget(note)
        form = QFormLayout()
        layout.addLayout(form)
        self.repeat = _spin(0, 60_000, repeat_ms, " ms")
        self.change = _spin(0, 60_000, change_ms, " ms")
        form.addRow(tr("acc.repeat"), self.repeat)
        form.addRow(tr("acc.change"), self.change)
        _buttons(self, layout)


class ScheduleDialog(QDialog):
    def __init__(self, parent, name: str):
        super().__init__(parent)
        self.setWindowTitle(tr("sch.title"))
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(tr("sch.intro", name=name)))
        form = QFormLayout()
        layout.addLayout(form)
        self.mode = QComboBox()
        self.mode.addItems([tr("sch.in"), tr("sch.at")])
        self.minutes = _spin(1, 1440, 5, " min")
        self.clock = QTimeEdit(QTime.currentTime().addSecs(300))
        self.clock.setDisplayFormat("HH:mm")
        form.addRow(tr("sch.when"), self.mode)
        form.addRow(tr("sch.delay"), self.minutes)
        form.addRow(tr("sch.time"), self.clock)
        self.mode.currentIndexChanged.connect(
            lambda i: (form.setRowVisible(self.minutes, i == 0), form.setRowVisible(self.clock, i == 1)))
        form.setRowVisible(self.clock, False)
        _buttons(self, layout)

    def seconds(self) -> int:
        """Secondes à attendre ; une heure déjà passée vise le lendemain."""
        if self.mode.currentIndex() == 0:
            return self.minutes.value() * 60
        wanted = QTime(self.clock.time().hour(), self.clock.time().minute())
        return QTime.currentTime().secsTo(wanted) % 86_400 or 86_400


class TrashDialog(QDialog):
    def __init__(self, parent, macros: list):
        super().__init__(parent)
        self.setWindowTitle(tr("trash.title"))
        self.setMinimumSize(360, 300)
        self.macros = macros
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(tr("trash.choose" if macros else "trash.empty")))
        self.list = QListWidget()
        self.list.setSelectionMode(QListWidget.MultiSelection)
        self.list.addItems([x.name for x in macros])
        layout.addWidget(self.list)
        _buttons(self, layout)

    def chosen(self) -> list:
        return [self.macros[i.row()].id for i in self.list.selectedIndexes()]
