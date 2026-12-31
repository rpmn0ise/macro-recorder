"""Point d'entrée : assemble les composants."""
from __future__ import annotations

import atexit
import os
import sys
from pathlib import Path


def data_directory() -> Path:
    override = os.environ.get("MACRO_RECORDER_DATA")
    if override:
        return Path(override)
    base = os.environ.get("APPDATA") or str(Path.home() / ".config")
    return Path(base) / "MacroRecorder"


def main() -> int:
    windows = sys.platform == "win32"
    if windows:
        from .win.api import set_dpi_awareness
        set_dpi_awareness()

    from PySide6.QtCore import QLockFile, QTimer
    from PySide6.QtWidgets import QApplication, QMessageBox

    from .core.engine import Engine
    from .core.player import Player
    from .core.settings import Settings
    from .core.storage import MacroStore
    from .ui.main_window import Bridge, MainWindow
    from .ui.theme import STYLE, dark_palette, install_french

    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setQuitOnLastWindowClosed(False)  # la fermeture est gérée par la fenêtre
    app.setPalette(dark_palette())
    install_french(app)
    app.setStyleSheet(STYLE)
    data = data_directory()
    try:
        store = MacroStore(data / "macros")
    except OSError as exc:
        QMessageBox.critical(None, "Macro Recorder", f"Dossier de données inaccessible :\n{exc}")
        return 1
    lock = QLockFile(str(data / "instance.lock"))  # deux hooks = tout enregistré en double
    if not lock.tryLock(100):
        QMessageBox.information(None, "Macro Recorder", "L'application est déjà ouverte.")
        return 0

    settings = Settings.load(data / "settings.json")
    if windows:
        from .win.backend import WinBackend
        backend = WinBackend(settings)
    else:
        from .core.null_backend import NullBackend
        backend = NullBackend()
    bridge = Bridge()
    player = Player(backend)
    engine = Engine(backend, settings, player, bridge.request.emit)

    def shutdown() -> None:
        player.stop()
        player.join(2)

    atexit.register(shutdown)  # relâche tout, même après une erreur inattendue
    window = MainWindow(engine, store, bridge, data)

    capture = None
    if windows:
        from .win.input_thread import InputThread
        capture = InputThread(engine.on_event)
        try:
            capture.start()
        except OSError as exc:
            QMessageBox.critical(None, "Macro Recorder", f"Capture clavier/souris impossible :\n{exc}")
            return 1

    def excepthook(kind, value, trace) -> None:
        shutdown()
        sys.__excepthook__(kind, value, trace)
        QMessageBox.critical(window, "Erreur", f"{kind.__name__} : {value}")

    sys.excepthook = excepthook
    window.show()
    window.offer_recovery()
    if not window.settings.tutorial_seen:
        QTimer.singleShot(300, window.start_tutorial)
    try:
        return app.exec()
    finally:
        shutdown()
        if capture:
            capture.stop()
