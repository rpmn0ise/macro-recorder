import time

import pytest

from macro_recorder.core import model as m
from macro_recorder.core.model import Action, Macro
from macro_recorder.core.player import IDLE, PAUSED, WAITING_FOCUS, Player, PlayOptions

from fakes import FakeBackend

OPT = PlayOptions(stop_binding={"vk": 0x78, "mods": []}, hotkeys={"stop": {"vk": 0x78, "mods": []}})


def held_macro(**kw):
    return Macro(actions=[Action(m.KEY_DOWN, vk=87, scan=17), Action(m.MOUSE_DOWN, x=1, y=2),
                          Action(m.WAIT, delay=60_000)], **kw)


def wait_for(condition, timeout=2.0):
    end = time.time() + timeout
    while not condition():
        assert time.time() < end, "condition jamais atteinte"
        time.sleep(0.005)


@pytest.fixture
def backend():
    return FakeBackend()


def start(backend, macro, options=OPT):
    states = []
    player = Player(backend, on_state=lambda s, r: states.append((s, str(r))))
    assert player.play(macro, options)
    return player, states


def held(backend):
    return backend.keys == {87} and backend.buttons == {"left"}


def test_stop_releases_everything_even_in_infinite_loop(backend):
    player, states = start(backend, held_macro(repeat_forever=True))
    wait_for(lambda: held(backend))
    began = time.perf_counter()
    player.stop()
    player.join(2)
    assert time.perf_counter() - began < 0.2
    assert not backend.keys and not backend.buttons
    assert states[-1] == (IDLE, "Lecture arrêtée")


def test_infinite_loop_of_empty_delays_stops(backend):
    player, _ = start(backend, Macro(actions=[Action(m.WAIT)], repeat_forever=True, repeat_delay_ms=0))
    time.sleep(0.05)
    player.stop()
    player.join(1)
    assert not player.running


def test_polling_fallback_stops(backend):
    player, _ = start(backend, held_macro())
    wait_for(lambda: held(backend))
    backend.combo = True
    player.join(2)
    assert not player.running and not backend.keys and not backend.buttons


@pytest.mark.parametrize("how", ["pause", "focus"])
def test_pause_and_focus_loss_release_then_restore(backend, how):
    player, states = start(backend, held_macro())
    wait_for(lambda: held(backend))
    if how == "pause":
        player.toggle_pause()
    else:
        backend.focused = False
    expected = PAUSED if how == "pause" else WAITING_FOCUS
    wait_for(lambda: player.state == expected)
    assert not backend.keys and not backend.buttons
    if how == "pause":
        player.toggle_pause()
    else:
        backend.focused = True
    wait_for(lambda: held(backend))
    player.stop()
    player.join(2)
    assert not backend.keys and not backend.buttons


def test_send_error_releases_and_reports(backend):
    backend.fail = 66
    macro = Macro(actions=[Action(m.KEY_DOWN, vk=87), Action(m.KEY_DOWN, vk=66)])
    player, states = start(backend, macro)
    player.join(2)
    assert not backend.keys
    assert states[-1][1].startswith("Erreur")


def test_unbalanced_macro_releases_at_end(backend):
    player, _ = start(backend, Macro(actions=[Action(m.KEY_DOWN, vk=87)]))
    player.join(2)
    assert not backend.keys


def test_repeat_count_and_hotkeys_skipped(backend):
    macro = Macro(actions=[Action(m.KEY_TAP, vk=65), Action(m.KEY_TAP, vk=0x78)],
                  repeat_count=3, repeat_delay_ms=0)
    player, _ = start(backend, macro)
    player.join(3)
    assert backend.log.count(("key", 65, True)) == 3
    assert not any(e[:2] == ("key", 0x78) for e in backend.log)


def test_window_offset_and_scale(backend):
    backend.rect = {"x": 500, "y": 100, "w": 400, "h": 200}
    macro = Macro(actions=[Action(m.MOVE, x=110, y=70), Action(m.MOVE, x=5, y=5)],
                  window={"x": 10, "y": 20, "w": 200, "h": 100})
    player, _ = start(backend, macro)
    player.join(2)
    assert backend.log == [("to", 700, 200), ("to", 5, 5)]


def test_speed(backend):
    macro = Macro(actions=[Action(m.WAIT, delay=2000)], speed=10)
    began = time.perf_counter()
    player, _ = start(backend, macro)
    player.join(3)
    assert 0.18 < time.perf_counter() - began < 0.5
