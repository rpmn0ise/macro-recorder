"""Boîtes de dialogue : saisie de touche, édition d'action, paramètres."""
from __future__ import annotations

import copy
import sys

from PySide6.QtCore import Qt, QTime, QTimer, Signal
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog, QDialogButtonBox,
                               QFormLayout, QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                               QPushButton, QScrollArea, QSpinBox, QTimeEdit, QVBoxLayout, QWidget)

from ..core import model as m
from ..core.hotkeys import ACTION_LABELS, ACTIONS, MODIFIER_VKS, describe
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
            self.setText("Appuie sur une touche…")
        elif self.binding.get("vk") or self.binding.get("scan"):
            self.setText(describe({"mods": self.binding.get("mods", []), "name": self.binding["name"]}))
        else:
            self.setText("Choisir une touche")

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
    box.button(QDialogButtonBox.Cancel).setText("Annuler")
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
        self.here = QPushButton("Lire la couleur en X, Y (dans 3 s)")
        self.mouse = QPushButton("Prendre le point sous la souris (dans 3 s)")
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
            popup.warn(self, "Pipette", "Couleur illisible à cet endroit.")
            return
        self.x.setValue(x)
        self.y.setValue(y)
        self.edit.setText(f"#{color:06X}")


class ActionDialog(QDialog):
    TYPES = ((m.CLICK, "Clic"), (m.KEY_TAP, "Touche"), (m.WAIT, "Attendre"),
             (m.WAIT_COLOR, "Attendre une couleur"), (m.RUN_MACRO, "Lancer une macro"),
             (m.LOOP_START, "Début de répétition"), (m.LOOP_END, "Fin de répétition"),
             (m.MOVE, "Déplacement"), (m.SCROLL, "Molette"), (m.MOUSE_DOWN, "Enfoncer un bouton"),
             (m.MOUSE_UP, "Relâcher un bouton"), (m.KEY_DOWN, "Enfoncer une touche"),
             (m.KEY_UP, "Relâcher une touche"), (m.MOVE_REL, "Mouvement relatif"))

    def __init__(self, parent, action: m.Action | None = None, backend=None, macros=(), title=""):
        super().__init__(parent)
        self.setWindowTitle(title or ("Modifier l'action" if action else "Ajouter une action"))
        self.setMinimumWidth(380)
        a = copy.copy(action) if action else m.Action(m.CLICK, delay=500, hold=50)
        layout = QVBoxLayout(self)
        self.form = form = QFormLayout()
        layout.addLayout(form)
        self.type = QComboBox()
        for value, label in self.TYPES:
            self.type.addItem(label, value)
        self.type.setCurrentIndex(self.type.findData(a.type))
        self.button = QComboBox()
        for value in m.BUTTONS:
            self.button.addItem(m.BUTTON_LABELS[value].capitalize(), value)
        self.button.setCurrentIndex(m.BUTTONS.index(a.button))
        key_name = a.name if a.type in m.KEY_TYPES else ""
        self.key = KeyButton({"vk": a.vk, "scan": a.scan, "ext": a.ext, "name": key_name}, False)
        self.macro = QComboBox()
        for macro in macros:
            self.macro.addItem(macro.name, macro.id)
        self.macro.setCurrentIndex(max(0, self.macro.findData(a.macro_id)))
        x, y = _spin(-100_000, 100_000, a.x), _spin(-100_000, 100_000, a.y)
        self.color = ColorField(a.color, backend, x, y)
        self.keep = QCheckBox("Continuer quand même si elle n'apparaît pas")
        self.keep.setChecked(a.keep_going)
        self.fields = {
            "delay": _spin(0, m.MAX_DELAY_MS, a.delay, " ms"),
            "button": self.button, "name": self.key, "macro_id": self.macro,
            "x": x, "y": y,
            "dx": _spin(-100_000, 100_000, a.dx), "dy": _spin(-100_000, 100_000, a.dy),
            "hold": _spin(0, m.MAX_DELAY_MS, a.hold, " ms"),
            "amount": _spin(-1000, 1000, int(a.amount / 120), " crans"),
            "color": self.color,
            "tolerance": _spin(0, 255, a.tolerance),
            "timeout": _spin(0, 86_400, a.timeout // 1000, " s"),
            "keep_going": self.keep,
            "times": _spin(1, 1_000_000, a.times, " ×"),
        }
        labels = {"delay": "Délai avant", "button": "Bouton", "name": "Touche", "macro_id": "Macro",
                  "x": "X", "y": "Y", "dx": "Décalage X", "dy": "Décalage Y", "hold": "Durée d'appui",
                  "amount": "Défilement (+ haut)", "color": "Couleur", "tolerance": "Tolérance",
                  "timeout": "Attendre au plus", "keep_going": "", "times": "Nombre de fois"}
        form.addRow("Type", self.type)
        for key, widget in self.fields.items():
            form.addRow(labels[key], widget)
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
            problem = "Choisis d'abord une touche."
        elif kind == m.WAIT_COLOR and self.color.value() is None:
            problem = "La couleur s'écrit sous la forme #RRGGBB."
        elif kind == m.RUN_MACRO and self.macro.currentData() is None:
            problem = "Aucune autre macro à lancer."
        if problem:
            popup.warn(self, "Action incomplète", problem)
            return
        super().accept()


class SettingsPage(QWidget):
    """Page des paramètres, dans la fenêtre principale."""

    saved = Signal()
    cancelled = Signal()
    capturing = Signal(bool)

    def __init__(self, settings, processes=()):
        super().__init__()
        self.settings = settings
        self.bindings = copy.deepcopy(settings.hotkeys)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(14)
        scroll = QScrollArea(widgetResizable=True, frameShape=QFrame.NoFrame)
        outer.addWidget(scroll, 1)
        content = QWidget()
        scroll.setWidget(content)
        columns = QHBoxLayout(content)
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

        keys = card(0, "Raccourcis")
        for action in ACTIONS:
            button = KeyButton(self.bindings[action], True)
            button.capturing.connect(self.capturing)
            keys.addRow(ACTION_LABELS[action], button)
        record = card(1, "Enregistrement")
        self.moves = check("Enregistrer les déplacements de souris", settings.record_moves)
        self.interval = _spin(5, 100, settings.move_interval_ms, " ms")
        self.camera = QComboBox()
        for value, label in (("never", "Non (bureau et logiciels)"),
                             ("right_button", "Pendant le clic droit (ex. Roblox)"),
                             ("always", "Toujours (vue subjective / Shift Lock)")):
            self.camera.addItem(label, value)
        self.camera.setCurrentIndex(self.camera.findData(settings.camera_mode))
        self.alt_tab = check("Ne pas enregistrer les Alt+Tab", settings.ignore_alt_tab)
        self.record_delay = _spin(0, 30, settings.record_delay_s, " s")
        record.addRow(self.moves)
        record.addRow("Précision des déplacements", self.interval)
        record.addRow("Caméra (jeux)", self.camera)
        record.addRow(self.alt_tab)
        record.addRow("Compte à rebours", self.record_delay)

        playback = card(1, "Lecture et cible")
        self.delay = _spin(0, 30, settings.start_delay_s, " s")
        self.use_target = check("Cibler un processus précis", settings.use_target)
        self.target = QComboBox()
        self.target.setEditable(True)
        self.target.addItems(list(processes))
        self.target.setCurrentText(settings.target_process)
        self.target.lineEdit().setPlaceholderText("ex. notepad.exe")
        self.focus = check("Mettre en attente si la cible n'est pas au premier plan", settings.require_focus)
        self.relative = check("Recaler les clics si la fenêtre cible a bougé", settings.window_relative)
        playback.addRow("Compte à rebours", self.delay)
        playback.addRow(self.use_target)
        playback.addRow("Processus cible", self.target)
        playback.addRow(self.focus)
        playback.addRow(self.relative)
        for widget in (self.target, self.focus, self.relative):
            widget.setEnabled(settings.use_target)
            self.use_target.toggled.connect(widget.setEnabled)

        comfort = card(0, "Confort")
        self.sounds = check("Sons au début et à la fin", settings.sounds)
        self.minibar = check("Afficher la mini-barre", settings.show_minibar)
        self.tray = check("Fermer la fenêtre la réduit près de l'horloge", settings.close_to_tray)
        for widget in (self.sounds, self.minibar, self.tray):
            comfort.addRow(widget)
        for side in sides:
            side.addStretch()
        row = QHBoxLayout()
        row.addStretch()
        cancel = QPushButton("Annuler")
        cancel.clicked.connect(lambda _=False: self.cancelled.emit())
        apply = QPushButton("Enregistrer les paramètres", objectName="accent")
        apply.clicked.connect(lambda _=False: self.apply())
        row.addWidget(cancel)
        row.addWidget(apply)
        outer.addLayout(row)

    def apply(self):
        if self.use_target.isChecked() and not self.target.currentText().strip():
            popup.warn(self, "Processus cible", "Choisis ou saisis un processus, ou désactive le ciblage.")
            return
        if not valid_hotkeys(self.bindings):
            popup.warn(self, "Raccourcis", "Chaque raccourci doit utiliser une touche différente.")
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
        self.saved.emit()


class HotkeyDialog(QDialog):
    def __init__(self, parent, name: str, binding: dict | None):
        super().__init__(parent)
        self.setWindowTitle("Raccourci de la macro")
        self.setMinimumWidth(360)
        self.binding = copy.deepcopy(binding) if binding else {"vk": 0, "mods": [], "name": ""}
        self.removed = False
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(f"Lancer « {name} » avec :"))
        layout.addWidget(KeyButton(self.binding, True))
        remove = QPushButton("Retirer le raccourci")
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
        self.setWindowTitle("Accélérer la macro")
        layout = QVBoxLayout(self)
        note = QLabel("Retire les trajets de souris et plafonne les attentes.\n"
                      "Les chargements (2 s et plus) et les attentes ajoutées sont conservés.")
        layout.addWidget(note)
        form = QFormLayout()
        layout.addLayout(form)
        self.repeat = _spin(0, 60_000, repeat_ms, " ms")
        self.change = _spin(0, 60_000, change_ms, " ms")
        form.addRow("Clic répété au même endroit", self.repeat)
        form.addRow("Clic ailleurs (menu possible)", self.change)
        _buttons(self, layout)


class ScheduleDialog(QDialog):
    def __init__(self, parent, name: str):
        super().__init__(parent)
        self.setWindowTitle("Programmer la lecture")
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(f"« {name} » démarrera (laisse l'outil ouvert et le PC allumé) :"))
        form = QFormLayout()
        layout.addLayout(form)
        self.mode = QComboBox()
        self.mode.addItems(["Dans un délai", "À une heure précise"])
        self.minutes = _spin(1, 1440, 5, " min")
        self.clock = QTimeEdit(QTime.currentTime().addSecs(300))
        self.clock.setDisplayFormat("HH:mm")
        form.addRow("Quand", self.mode)
        form.addRow("Délai", self.minutes)
        form.addRow("Heure", self.clock)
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
        self.setWindowTitle("Corbeille")
        self.setMinimumSize(360, 300)
        self.macros = macros
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Sélectionne les macros à restaurer." if macros else "La corbeille est vide."))
        self.list = QListWidget()
        self.list.setSelectionMode(QListWidget.MultiSelection)
        self.list.addItems([x.name for x in macros])
        layout.addWidget(self.list)
        _buttons(self, layout)

    def chosen(self) -> list:
        return [self.macros[i.row()].id for i in self.list.selectedIndexes()]
