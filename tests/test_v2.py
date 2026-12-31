import json

import pytest

from macro_recorder.core import model as m
from macro_recorder.core.engine import Engine, now_ms
from macro_recorder.core.events import InputEvent
from macro_recorder.core.model import Action as A, Macro, MacroError
from macro_recorder.core.player import Player, PlayOptions
from macro_recorder.core.settings import Settings
from macro_recorder.core.storage import MacroStore

from fakes import FakeBackend

OPT = dict(require_focus=False)


def run(macro, backend, library=None):
    states = []
    player = Player(backend, on_state=lambda s, r: states.append(str(r)))
    assert player.play(macro, PlayOptions(library=library or {}, **OPT))
    player.join(5)
    assert not player.running and not backend.keys and not backend.buttons
    return states[-1]


def tap(vk):
    return A(m.KEY_TAP, vk=vk)


def pressed(backend):
    return [e[1] for e in backend.log if e[0] == "key" and e[2]]


def test_nested_loops_and_unclosed_loop():
    backend = FakeBackend()
    macro = Macro(actions=[A(m.LOOP_START, times=2), tap(65), A(m.LOOP_START, times=3), tap(66),
                           A(m.LOOP_END), A(m.LOOP_END), A(m.LOOP_END), A(m.LOOP_START, times=2), tap(67)])
    assert run(macro, backend) == "Lecture terminée"
    assert pressed(backend) == [65, 66, 66, 66] * 2 + [67, 67]


def test_duration_counts_loops():
    macro = Macro(actions=[A(m.LOOP_START, times=3), A(m.WAIT, delay=100), A(m.LOOP_END), A(m.WAIT, delay=7)])
    assert macro.duration_ms() == 307


def test_run_macro_and_recursion():
    backend = FakeBackend()
    child = Macro(name="enfant", actions=[tap(70)])
    parent = Macro(actions=[A(m.RUN_MACRO, macro_id=child.id, name="enfant", times=2), tap(71)])
    assert run(parent, backend, {child.id: child}) == "Lecture terminée"
    assert pressed(backend) == [70, 70, 71]
    child.actions = [A(m.KEY_DOWN, vk=1), A(m.RUN_MACRO, macro_id=child.id, times=1)]
    assert "elle-même" in run(parent, FakeBackend(), {child.id: child})
    assert "introuvable" in run(parent, FakeBackend())


def test_wait_color():
    backend = FakeBackend()
    backend.screen = {(5, 5): 0x101214}
    wait = A(m.WAIT_COLOR, x=5, y=5, color=0x101010, tolerance=10, timeout=100)
    assert run(Macro(actions=[wait, tap(65)]), backend) == "Lecture terminée"
    assert pressed(backend) == [65]
    wait.color = 0xFF0000
    backend = FakeBackend()
    backend.screen = {(5, 5): 0}
    assert "non apparue" in run(Macro(actions=[wait, tap(65)]), backend)
    assert not pressed(backend)
    wait.keep_going = True
    assert run(Macro(actions=[wait, tap(65)]), backend) == "Lecture terminée"


def test_color_hotkey_only_while_recording():
    backend = FakeBackend()
    backend.screen = {(7, 8): 0xABCDEF}
    engine = Engine(backend, Settings(), Player(backend), lambda a: None)

    def f10(down):
        return engine.on_event(InputEvent("key", now_ms(), down=down, vk=0x79))

    assert not f10(True) and not f10(False)  # hors enregistrement : la touche passe
    engine.start_recording()
    assert f10(True) and f10(False)
    actions = engine.stop_recording()
    assert [(a.type, a.x, a.y, a.color) for a in actions] == [(m.WAIT_COLOR, 7, 8, 0xABCDEF)]


def test_jitter_during_click_is_one_click():
    from macro_recorder.core.recorder import compact
    result = compact([A(m.MOUSE_DOWN, x=10, y=10), A(m.MOVE, delay=20, x=11, y=10),
                      A(m.MOUSE_UP, delay=50, x=11, y=11)])
    assert [(a.type, a.hold) for a in result] == [(m.CLICK, 70)]


def test_accelerate_never_shortens_a_held_key():
    result = m.accelerate([A(m.KEY_DOWN, vk=87, delay=900), A(m.KEY_UP, vk=87, delay=1500)])
    assert [a.delay for a in result] == [180, 1500]


def test_backup_restore_keeps_links_and_never_overwrites(tmp_path):
    source, target = MacroStore(tmp_path / "a"), MacroStore(tmp_path / "b")
    child = Macro(name="enfant", actions=[tap(65)], folder="Jeux", favorite=True,
                  hotkey={"vk": 0x70, "mods": [], "name": "F1"})
    parent = Macro(name="parent", actions=[A(m.RUN_MACRO, macro_id=child.id, times=2)])
    source.save(child)
    source.save(parent)
    archive = tmp_path / "s.zip"
    assert source.backup(archive) == 2
    assert target.restore(archive) == (2, 0)
    assert target.restore(archive) == (0, 2)
    changed = Macro.from_dict(child.to_dict())
    changed.name = "modifiée"
    target.save(changed)
    assert target.restore(archive) == (1, 1)
    assert {x.name for x in target.load_all()} == {"modifiée", "parent", "enfant (restaurée)"}
    (tmp_path / "bad.zip").write_text("pas un zip")
    with pytest.raises(MacroError):
        target.restore(tmp_path / "bad.zip")


def test_trash_restore(tmp_path):
    store = MacroStore(tmp_path)
    macro = Macro(name="x")
    store.save(macro)
    store.delete(macro.id)
    assert [x.name for x in store.trash_list()] == ["x"]
    store.restore_from_trash(macro.id)
    assert [x.name for x in store.load_all()] == ["x"]


def test_old_settings_keep_custom_keys(tmp_path):
    old = {a: {"vk": vk, "mods": [], "name": "k"}
           for a, vk in (("record", 0x79), ("play", 0x76), ("pause", 0x77), ("stop", 0x78))}
    (tmp_path / "s.json").write_text(json.dumps({"hotkeys": old}))
    keys = Settings.load(tmp_path / "s.json").hotkeys
    assert keys["record"]["vk"] == 0x79 and keys["color"]["vk"] == 0x7A
