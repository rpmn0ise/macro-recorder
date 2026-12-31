"""Boîtes de dialogue affichées À L'INTÉRIEUR de la fenêtre principale (voile + carte)."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QEvent, QEventLoop, QStandardPaths, Qt, QUrl
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QFileDialog, QFrame, QGridLayout,
                               QInputDialog, QLabel, QScrollArea, QSplitter,
                               QVBoxLayout, QWidget)

from ..i18n import tr


class Overlay(QWidget):
    def __init__(self, root: QWidget, dialog: QDialog):
        super().__init__(root)
        self.root, self.dialog = root, dialog
        self.setObjectName("overlay")
        self.setAttribute(Qt.WA_StyledBackground)
        card = QFrame(objectName="popup")
        inner = QVBoxLayout(card)
        inner.setContentsMargins(24, 20, 24, 20)
        inner.setSpacing(14)
        inner.addWidget(QLabel(dialog.windowTitle(), objectName="popupTitle"))
        dialog.setWindowFlags(Qt.Widget)
        inner.addWidget(dialog)
        # Petit écran ou mise à l'échelle : le dialogue défile au lieu d'être coupé.
        holder = QWidget()
        QGridLayout(holder).addWidget(card, 0, 0, Qt.AlignCenter)
        scroll = QScrollArea(widgetResizable=True, frameShape=QFrame.NoFrame)
        scroll.setWidget(holder)
        holder.setAutoFillBackground(False)
        scroll.viewport().setAutoFillBackground(False)
        scroll.setStyleSheet("QScrollArea, QScrollArea > QWidget > QWidget { background: transparent; }")
        grid = QGridLayout(self)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.addWidget(scroll, 0, 0)
        root.installEventFilter(self)

    def eventFilter(self, watched, event):
        if watched is self.root and event.type() == QEvent.Resize:
            self.setGeometry(self.root.rect())
        return False


def is_open(window) -> bool:
    return bool(getattr(window, "popups", None))


def run(parent: QWidget, dialog: QDialog) -> bool:
    """Équivalent de dialog.exec(), sans ouvrir de fenêtre."""
    window = parent.window()
    root = getattr(window, "popup_root", None)
    if root is None:
        return bool(dialog.exec())
    if not window.isVisible() or window.isMinimized():
        window.showNormal()
    below = window.popups[-1] if window.popups else window.popup_content
    overlay = Overlay(root, dialog)
    below.setEnabled(False)
    window.popups.append(overlay)
    loop = QEventLoop()
    dialog.finished.connect(loop.quit)
    overlay.setGeometry(root.rect())
    overlay.show()
    overlay.raise_()
    dialog.show()
    dialog.setFocus()
    loop.exec()
    result = dialog.result() == QDialog.Accepted
    window.popups.remove(overlay)
    below.setEnabled(True)
    root.removeEventFilter(overlay)
    overlay.hide()
    overlay.deleteLater()  # le contenu du dialogue reste lisible jusqu'au retour à la boucle
    return result


def _message(parent, title: str, text: str, choices: bool, yes: str = "OK") -> bool:
    dialog = QDialog()
    dialog.setWindowTitle(title)
    layout = QVBoxLayout(dialog)
    layout.setContentsMargins(0, 0, 0, 0)
    label = QLabel(text, wordWrap=True)
    label.setTextFormat(Qt.PlainText)
    label.setMinimumWidth(380)
    dialog.setMinimumWidth(380)
    layout.addWidget(label)
    buttons = QDialogButtonBox()
    accept = buttons.addButton(yes, QDialogButtonBox.AcceptRole)
    accept.setObjectName("accent")
    if choices:
        buttons.addButton(tr("common.cancel"), QDialogButtonBox.RejectRole)
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    layout.addWidget(buttons)
    return run(parent, dialog)


def warn(parent, title: str, text: str) -> None:
    _message(parent, title, text, False)


def ask(parent, title: str, text: str, yes: str = "") -> bool:
    return _message(parent, title, text, True, yes or tr("common.yes"))


def _input(parent, title: str, label: str) -> QInputDialog:
    dialog = QInputDialog()
    dialog.setWindowTitle(title)
    dialog.setLabelText(label)
    dialog.setCancelButtonText(tr("common.cancel"))
    dialog.setOkButtonText(tr("common.ok"))
    dialog.setMinimumWidth(360)
    return dialog


def get_int(parent, title: str, label: str, value: int, low: int, high: int) -> tuple[int, bool]:
    dialog = _input(parent, title, label)
    dialog.setInputMode(QInputDialog.IntInput)
    dialog.setIntRange(low, high)
    dialog.setIntValue(value)
    ok = run(parent, dialog)
    return dialog.intValue(), ok


def get_folder(parent, choices: list, current: str) -> tuple[str, bool]:
    dialog = _input(parent, tr("file.folder"), tr("file.folder_label"))
    dialog.setComboBoxItems(choices)
    dialog.setComboBoxEditable(True)
    dialog.setTextValue(current)
    ok = run(parent, dialog)
    return dialog.textValue(), ok


def pick_file(parent, title: str, pattern: str, save_name: str = "") -> str:
    dialog = QFileDialog()
    dialog.setOption(QFileDialog.DontUseNativeDialog)
    dialog.setOption(QFileDialog.DontConfirmOverwrite)  # confirmé ci-dessous, dans la fenêtre
    dialog.setWindowTitle(title)
    dialog.setNameFilter(pattern)
    area = parent.window().size()
    dialog.setMinimumSize(min(760, max(480, area.width() - 120)), min(440, max(260, area.height() - 150)))
    for label, text in ((QFileDialog.LookIn, tr("file.look_in")), (QFileDialog.FileName, tr("file.name")),
                        (QFileDialog.FileType, tr("file.type")), (QFileDialog.Reject, tr("common.cancel")),
                        (QFileDialog.Accept, tr("file.save" if save_name else "file.open"))):
        dialog.setLabelText(label, text)
    splitter = dialog.findChild(QSplitter)
    if splitter:
        splitter.setSizes([170, 570])
    places = [QStandardPaths.writableLocation(x) for x in (
        QStandardPaths.HomeLocation, QStandardPaths.DesktopLocation,
        QStandardPaths.DocumentsLocation, QStandardPaths.DownloadLocation)]
    dialog.setSidebarUrls([QUrl.fromLocalFile(p) for p in places if p])
    dialog.setDirectory(places[2] or places[0])
    if save_name:
        dialog.setAcceptMode(QFileDialog.AcceptSave)
        dialog.setDefaultSuffix(Path(save_name).suffix.lstrip("."))
        dialog.selectFile(save_name)
    else:
        dialog.setFileMode(QFileDialog.ExistingFile)
    if not run(parent, dialog) or not dialog.selectedFiles():
        return ""
    path = dialog.selectedFiles()[0]
    if save_name and Path(path).exists() and not ask(
            parent, tr("file.overwrite_title"), tr("file.overwrite_text", name=Path(path).name),
            tr("dlg.replace")):
        return ""
    return path
