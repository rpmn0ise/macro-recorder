"""Non-régression des corrections 2.3.0."""
import copy
import json
import time

import pytest

from macro_recorder import __version__, i18n
from macro_recorder.core import model as m
from macro_recorder.core.hotkeys import DEFAULT_BINDINGS, describe, global_conflicts
from macro_recorder.core.model import Action, Macro
from macro_recorder.core.player import Player, PlayOptions
from macro_recorder.core.settings import Settings, valid_hotkeys

from fakes import FakeBackend


@pytest.fixture(autouse=True)
def french():
    yield
    i18n.set_language("fr")


def ctrl_r():
    keys = copy.deepcopy(DEFAULT_BINDINGS)
    keys["record"] = {"vk": 0x52, "mods": ["ctrl"], "name": "R"}
    return keys


def pressed(macro):
    backend = FakeBackend()
    player = Player(backend)
    assert player.play(macro, PlayOptions(require_focus=False, hotkeys=ctrl_r()))
    player.join(3)
    assert not backend.keys
    return [e[1] for e in backend.log if e[0] == "key" and e[2]]


def test_hotkey_letter_is_replayed_without_its_modifier():
    assert pressed(Macro(actions=[Action(m.KEY_TAP, vk=0x52)])) == [0x52]


def test_exact_hotkey_combination_is_still_skipped():
    actions = [Action(m.KEY_DOWN, vk=0xA2), Action(m.KEY_DOWN, vk=0x52), Action(m.KEY_UP, vk=0x52),
               Action(m.KEY_UP, vk=0xA2), Action(m.KEY_TAP, vk=0x52)]
    assert pressed(Macro(actions=actions)) == [0xA2, 0x52]


def test_single_letter_global_hotkey_is_refused(tmp_path):
    keys = copy.deepcopy(DEFAULT_BINDINGS)
    keys["play"] = {"vk": 0x41, "mods": [], "name": "A"}
    assert not valid_hotkeys(keys)
    keys["record"] = {"vk": 0x75, "mods": ["ctrl"], "name": "F6"}
    (tmp_path / "s.json").write_text(json.dumps({"hotkeys": keys}))
    loaded = Settings.load(tmp_path / "s.json").hotkeys
    assert loaded["play"]["name"] == "F7"  # seul le raccourci fautif change
    assert loaded["record"]["mods"] == ["ctrl"]


def test_global_change_conflicts():
    a = Macro(name="a", hotkey={"vk": 0x52, "mods": ["ctrl"], "name": "R"})
    b = Macro(name="b", hotkey={"vk": 0x54, "mods": ["ctrl"], "name": "T"})
    assert global_conflicts(ctrl_r(), [a, b]) == [a]


def test_wait_color_timeout_includes_pixel_reading():
    class Slow(FakeBackend):
        def pixel(self, x, y):
            time.sleep(0.05)
            return 0

    player = Player(Slow())
    wait = Action(m.WAIT_COLOR, color=0xFFFFFF, tolerance=0, timeout=300, keep_going=True)
    began = time.perf_counter()
    assert player.play(Macro(actions=[wait]), PlayOptions(require_focus=False))
    player.join(5)
    assert 0.28 < time.perf_counter() - began < 0.5  # l'ancien calcul donnait environ 0,8 s


def test_language_setting_and_key_names(tmp_path):
    assert Settings().language == "fr"
    Settings(language="en").save(tmp_path / "s.json")
    assert Settings.load(tmp_path / "s.json").language == "en"
    binding = {"vk": 0x20, "mods": ["shift"], "name": "Espace"}
    assert describe(binding) == "Maj+Espace"
    i18n.set_language("en")
    assert describe(binding) == "Shift+Space" and binding["name"] == "Espace"


def test_window_language_switch_small_size_and_conflict(tmp_path, monkeypatch):
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication

    from macro_recorder.core.engine import Engine
    from macro_recorder.core.storage import MacroStore
    from macro_recorder.ui import popup
    from macro_recorder.ui.main_window import Bridge, MainWindow

    app = QApplication.instance() or QApplication([])
    bridge, settings = Bridge(), Settings(sounds=False, tutorial_seen=True)
    engine = Engine(FakeBackend(), settings, Player(FakeBackend()), bridge.request.emit)
    store = MacroStore(tmp_path / "macros")
    store.save(Macro(name="Sans dossier", folder="Sans dossier",
                     hotkey={"vk": 0x70, "mods": [], "name": "F1"}))
    window = MainWindow(engine, store, bridge, tmp_path)
    window.show()
    window.resize(900, 500)
    app.processEvents()
    assert (window.width(), window.height()) == (900, 500)
    assert window.version.text() == f"v{__version__}"

    window.open_settings()
    window.settings_page.language.setCurrentIndex(window.settings_page.language.findData("en"))
    window.settings_page.apply()
    app.processEvents()
    assert window.record_button.text() == "●  Record  (F6)"
    assert window.status.text() == "Settings saved"
    assert window.current.name == "Sans dossier"  # nom personnalisé jamais traduit

    # Un raccourci global qui écrase celui d'une macro demande confirmation.
    monkeypatch.setattr(popup, "ask", lambda *a: False)
    window.open_settings()
    window.settings_page.bindings["play"].update(vk=0x70, name="F1")
    window.settings_page.apply()
    assert settings.hotkeys["play"]["vk"] == 0x76 and store.load_all()[0].hotkey
    monkeypatch.setattr(popup, "ask", lambda *a: True)
    window.settings_page.apply()
    app.processEvents()
    assert settings.hotkeys["play"]["vk"] == 0x70 and not store.load_all()[0].hotkey

    shown = []
    monkeypatch.setattr(popup, "warn", lambda *a: shown.append(a[2]))
    bridge.error.emit("boom")
    for _ in range(3):
        app.processEvents()
    assert len(shown) == 1 and "boom" in shown[0]
    window.close()
