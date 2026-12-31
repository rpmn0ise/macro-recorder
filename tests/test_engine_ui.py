import os
import time

import pytest

pytest.importorskip("PySide6")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from macro_recorder.core.engine import Engine
from macro_recorder.core.events import InputEvent
from macro_recorder.core.model import Action, Macro
from macro_recorder.core.player import Player
from macro_recorder.core.settings import Settings
from macro_recorder.core.storage import MacroStore
from macro_recorder.ui.main_window import Bridge, MainWindow

from fakes import FakeBackend


def test_record_save_edit_play(tmp_path):
    app = QApplication.instance() or QApplication([])
    backend, bridge = FakeBackend(), Bridge()
    player = Player(backend)
    engine = Engine(backend, Settings(), player, bridge.request.emit)
    window = MainWindow(engine, MacroStore(tmp_path / "macros"), bridge, tmp_path)

    def key(vk, down):
        return engine.on_event(InputEvent("key", _now(), down=down, vk=vk, name="Z"))

    assert key(0x75, True) and key(0x75, False)  # F6 intercepté
    app.processEvents()
    assert engine.recorder.state == "recording"
    key(90, True)
    window._save_recovery()
    assert window.recovery_path.exists()
    key(90, False)
    key(0x75, True), key(0x75, False)
    app.processEvents()
    assert engine.recorder.state == "idle" and not window.recovery_path.exists()
    assert [a.type for a in window.current.actions] == ["key_tap"]

    window._delay_edited(0, 40)
    app.processEvents()
    assert window.store.load_all()[0].actions[0].delay == 40
    window.undo_edit()
    assert window.current.actions[0].delay != 40

    window.play()
    player.join(2)
    app.processEvents()
    assert ("key", 90, True) in backend.log and not backend.keys
    window.close()


def _now():
    from macro_recorder.core.engine import now_ms
    return now_ms()


def test_target_is_optional(tmp_path):
    backend = FakeBackend()
    backend.focused, backend.rect = False, {"x": 100, "y": 0, "w": 100, "h": 100}
    engine = Engine(backend, Settings(), Player(backend), lambda a: None)
    macro = Macro(actions=[Action("move", x=5, y=5)], window={"x": 0, "y": 0, "w": 100, "h": 100},
                  window_process="a.exe")
    assert engine.play(macro)
    engine.player.join(2)
    assert backend.log == [("to", 5, 5)]  # ni attente ni recalage

    engine.settings.use_target, engine.settings.target_process = True, "a.exe"
    backend.log.clear()
    assert engine.play(macro)
    time.sleep(0.1)
    assert engine.player.state == "waiting_focus" and not backend.log
    backend.focused = True
    engine.player.join(2)
    assert backend.log == [("to", 105, 5)]


def test_clicks_only_mode_keeps_timing(tmp_path):
    app = QApplication.instance() or QApplication([])
    backend, bridge = FakeBackend(), Bridge()
    engine = Engine(backend, Settings(), Player(backend), bridge.request.emit)
    window = MainWindow(engine, MacroStore(tmp_path / "macros"), bridge, tmp_path)
    window.clicks_only.setChecked(True)
    assert Settings.load(tmp_path / "settings.json").record_moves is False
    assert engine.start_recording()
    t = _now()
    for offset, kind, down in ((100, "button", True), (150, "button", False), (600, "move", False),
                               (1150, "button", True), (1200, "button", False)):
        engine.on_event(InputEvent(kind, t + offset, down=down, x=5, y=5))
    actions = engine.stop_recording()
    assert [a.type for a in actions] == ["click", "click"]
    assert 990 <= actions[1].delay <= 1010
    window.close()
    app.processEvents()


def test_buttons_show_configured_keys(tmp_path):
    app = QApplication.instance() or QApplication([])
    backend, bridge, settings = FakeBackend(), Bridge(), Settings()
    settings.hotkeys["play"] = {"vk": 0x7A, "mods": ["ctrl"], "name": "F11"}
    engine = Engine(backend, settings, Player(backend), bridge.request.emit)
    window = MainWindow(engine, MacroStore(tmp_path / "macros"), bridge, tmp_path)
    assert window.record_button.text().endswith("(F6)")
    assert window.play_button.text().endswith("(Ctrl+F11)")
    window.close()
    app.processEvents()


def test_library_folders_hotkeys_insert_and_loop(tmp_path, monkeypatch):
    from macro_recorder.ui import popup
    app = QApplication.instance() or QApplication([])
    backend, bridge = FakeBackend(), Bridge()
    store = MacroStore(tmp_path / "macros")
    first = Macro(name="a", actions=[Action("key_tap", vk=65), Action("key_tap", vk=66)],
                  folder="Jeux", hotkey={"vk": 0x70, "mods": [], "name": "F1"})
    store.save(first)
    store.save(Macro(name="b", favorite=True))
    engine = Engine(backend, Settings(sounds=False), Player(backend), bridge.request.emit)
    window = MainWindow(engine, store, bridge, tmp_path)
    groups = [window.list.topLevelItem(i).text(0) for i in range(window.list.topLevelItemCount())]
    assert groups == ["★ Favoris", "Jeux"]
    window._select(first.id)

    # Raccourci de macro : intercepté et joué
    assert engine.on_event(InputEvent("key", _now(), down=True, vk=0x70))
    engine.on_event(InputEvent("key", _now(), down=False, vk=0x70))
    app.processEvents()
    engine.player.join(3)
    app.processEvents()
    assert ("key", 65, True) in backend.log

    # Insertion d'un enregistrement entre les deux touches
    window.table.selectRow(0)
    window.record_insert()
    engine.on_event(InputEvent("key", _now(), down=True, vk=67))
    engine.on_event(InputEvent("key", _now(), down=False, vk=67))
    window.finish_recording()
    assert [a.vk for a in window.current.actions] == [65, 67, 66]
    window.undo_edit()
    assert [a.vk for a in window.current.actions] == [65, 66]
    window.redo_edit()
    assert [a.vk for a in window.current.actions] == [65, 67, 66]

    monkeypatch.setattr(popup, "get_int", lambda *a: (4, True))
    window.table.selectRow(1)
    window.wrap_loop()
    assert [a.type for a in window.current.actions][1:4] == ["loop_start", "key_tap", "loop_end"]
    window.table.selectRow(0)
    window.copy_actions()
    window.paste_actions()
    assert [a.vk for a in window.current.actions][:2] == [65, 65]

    # Compte à rebours annulable par F6, programmation annulée par Arrêter
    engine.settings.record_delay_s = 3
    window.toggle_record()
    assert window.countdown and engine.recorder.state == "idle"
    window.toggle_record()
    assert window.countdown is None
    window.schedule = (9e12, first.id)
    window.stop()
    assert window.schedule is None
    window.quit()
    app.processEvents()


def test_everything_stays_in_one_window(tmp_path):
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QDialog

    from macro_recorder.ui import popup
    from macro_recorder.ui.guide import SECTIONS

    app = QApplication.instance() or QApplication([])
    bridge = Bridge()
    engine = Engine(FakeBackend(), Settings(sounds=False), Player(FakeBackend()), bridge.request.emit)
    window = MainWindow(engine, MacroStore(tmp_path / "macros"), bridge, tmp_path)
    window.show()

    def windows():
        return [w for w in app.topLevelWidgets() if w.isVisible() and w is not window]

    window.open_settings()
    assert window.pages.currentWidget() is window.settings_host and not windows()
    window.on_request("record")  # ignoré sur la page des paramètres
    assert engine.recorder.state == "idle"
    window.settings_page.sounds.setChecked(False)
    window.settings_page.delay.setValue(4)
    window.settings_page.apply()
    assert Settings.load(tmp_path / "settings.json").start_delay_s == 4
    assert window.pages.currentWidget() is window.editor

    window.open_guide()
    for row in range(len(SECTIONS)):
        assert "{" not in window.guide_page.page(row)
    window.guide_page.search.setText("caméra")
    assert any(window.guide_page.topics.item(i).isHidden() for i in range(len(SECTIONS)))
    window.show_editor()

    seen = []

    def inspect():
        seen.append((popup.is_open(window), windows(), window.popup_content.isEnabled()))
        window.popups[-1].dialog.done(QDialog.Accepted)

    QTimer.singleShot(50, inspect)
    assert popup.ask(window, "t", "question")
    assert seen == [(True, [], False)] and not popup.is_open(window) and window.popup_content.isEnabled()
    QTimer.singleShot(50, inspect)
    assert popup.get_int(window, "t", "n", 5, 0, 9) == (5, True)
    QTimer.singleShot(50, inspect)
    popup.pick_file(window, "t", "Macro (*.json)")
    assert all(not w for _, w, _ in seen)

    QTimer.singleShot(50, window.close)  # fermer avec un dialogue ouvert ne bloque pas
    assert not popup.ask(window, "t", "question")
    app.processEvents()
