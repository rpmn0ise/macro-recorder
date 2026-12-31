import copy
import json

import pytest

from macro_recorder.core import model as m
from macro_recorder.core.hotkeys import DEFAULT_BINDINGS, HotkeyMatcher
from macro_recorder.core.model import Action, Macro, MacroError
from macro_recorder.core.settings import Settings
from macro_recorder.core.storage import MacroStore
from macro_recorder.win.defs import normalize


def sample():
    return Macro(name="Test é", actions=[Action(m.CLICK, delay=5, x=-10, y=3, hold=40)])


def test_roundtrip_backup_and_recovery(tmp_path):
    store = MacroStore(tmp_path)
    macro = sample()
    store.save(macro)
    macro.name = "v2"
    store.save(macro)
    assert store.load_all()[0].name == "v2"
    store.path_of(macro.id).write_text("{tronqué", encoding="utf-8")
    loaded = store.load_all()
    assert loaded[0].name == "Test é" and store.errors


def test_crash_during_write_keeps_previous_file(tmp_path, monkeypatch):
    store = MacroStore(tmp_path)
    macro = sample()
    store.save(macro)

    def boom(*a, **k):
        raise KeyboardInterrupt

    monkeypatch.setattr("macro_recorder.core.storage.json.dump", boom)
    macro.name = "perdu"
    with pytest.raises(KeyboardInterrupt):
        store.save(macro)
    assert store.load_all()[0].name == "Test é"


def test_import_rejects_bad_data_and_path_ids(tmp_path):
    store = MacroStore(tmp_path / "lib")
    source = tmp_path / "in.json"
    data = sample().to_dict()
    data["id"] = "../../evil"
    source.write_text(json.dumps(data), encoding="utf-8")
    imported = store.import_file(source)
    assert store.path_of(imported.id).parent == store.directory and ".." not in imported.id
    for bad in ({"type": "exec"}, {"type": "move", "x": "1"}, {"type": "wait", "delay": -1}):
        data["actions"] = [bad]
        source.write_text(json.dumps(data), encoding="utf-8")
        with pytest.raises(MacroError):
            store.import_file(source)


def test_delete_goes_to_trash(tmp_path):
    store = MacroStore(tmp_path)
    macro = sample()
    store.save(macro)
    store.save(macro)
    store.delete(macro.id)
    assert store.load_all() == [] and (tmp_path / "corbeille" / f"{macro.id}.json").exists()


def test_hotkeys():
    matcher = HotkeyMatcher(copy.deepcopy(DEFAULT_BINDINGS))
    assert matcher.process(0x75, True) == ("record", True)
    assert matcher.process(0x75, True) == (None, True)
    assert matcher.process(0x75, False) == (None, True)
    matcher.process(0xA0, True)  # Maj maintenue
    assert matcher.process(0x76, True) == (None, False)
    assert matcher.process(0x78, True) == ("stop", True)


def test_duplicate_hotkeys_fall_back_to_defaults(tmp_path):
    s = Settings()
    s.hotkeys["play"]["vk"] = s.hotkeys["record"]["vk"]
    s.save(tmp_path / "s.json")
    assert Settings.load(tmp_path / "s.json").hotkeys["play"]["vk"] == 0x76


@pytest.mark.parametrize("size", [1280, 1920, 2560, 3840, 7680])
def test_every_pixel_maps_back_exactly(size):
    for x in range(size):
        assert normalize(x - 1920, -1920, size) * size >> 16 == x
