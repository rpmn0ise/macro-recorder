from macro_recorder.core import model as m
from macro_recorder.core.events import InputEvent as E
from macro_recorder.core.recorder import Recorder


def key(t, down, vk=90):
    return E("key", t, down=down, vk=vk, scan=17, name="Z")


def button(t, down, name="left", x=450, y=320, **kw):
    return E("button", t, down=down, button=name, x=x, y=y, **kw)


def record(events, **kw):
    r = Recorder(**kw)
    r.start(0)
    for e in events:
        r.feed(e)
    return r.stop(5000)


def test_merge_and_real_delays():
    actions = record([button(100, True), button(150, False), key(800, True), key(830, True), key(900, False)])
    assert [(a.type, a.delay, a.hold) for a in actions] == [(m.CLICK, 100, 50), (m.KEY_TAP, 650, 100)]


def test_held_keys_are_released_at_stop_and_orphan_ups_dropped():
    actions = record([button(5, False), key(10, False, vk=13), key(100, True), E("move", 200, x=1, y=1)])
    assert [a.type for a in actions] == [m.KEY_DOWN, m.MOVE, m.KEY_UP]


def test_pause_excluded_from_timing():
    r = Recorder()
    r.start(0)
    r.feed(key(100, True))
    r.pause(200)
    r.feed(key(5000, True, vk=65))
    r.resume(10_200)
    r.feed(button(10_300, True))
    r.feed(button(10_350, False))
    actions = r.stop(10_400)
    assert [a.type for a in actions] == [m.KEY_TAP, m.CLICK]
    assert actions[1].delay == 100


def test_camera_drag_records_relative_motion():
    actions = record([button(10, True, "right"), E("move", 30, x=900, y=900),
                      E("raw", 40, dx=12, dy=-3), E("raw", 45, dx=8, dy=1), button(100, False, "right")], camera_mode="right_button")
    assert [a.type for a in actions] == [m.MOUSE_DOWN, m.MOVE_REL, m.MOVE_REL, m.MOUSE_UP]
    assert sum(a.dx for a in actions) == 20 and sum(a.dy for a in actions) == -2


def test_throttled_moves_keep_final_position():
    actions = record([E("move", 0, x=1, y=1), E("move", 3, x=2, y=2), E("move", 6, x=3, y=3),
                      button(50, True), button(60, False)])
    assert [(a.x, a.y) for a in actions if a.type == m.MOVE] == [(1, 1), (3, 3)]


def test_own_window_is_ignored():
    assert record([button(1, True, own_window=True), button(2, False, own_window=True)]) == []


def test_alt_tab_kept_by_default_and_removed_on_request():
    events = [key(100, True, vk=0xA4), key(150, True, vk=9), key(200, False, vk=9),
              key(300, False, vk=0xA4), button(1000, True), button(1050, False)]
    assert any(a.vk == 9 for a in record(events))
    actions = record(events, ignore_alt_tab=True)
    assert [(a.type, a.delay) for a in actions] == [(m.CLICK, 1000)]


def test_accelerate_drops_travel_but_keeps_drags_and_waits():
    A = m.Action
    actions = [A(m.MOVE, delay=300), A(m.CLICK, delay=900), A(m.WAIT, delay=2000),
               A(m.MOUSE_DOWN, delay=500), A(m.MOVE, delay=40, x=9), A(m.MOUSE_UP, delay=40),
               A(m.MOVE, delay=700)]
    result = m.accelerate(actions)
    assert [(a.type, a.delay) for a in result] == [
        (m.CLICK, 600), (m.WAIT, 2000), (m.MOUSE_DOWN, 180), (m.MOVE, 40), (m.MOUSE_UP, 40)]
    assert actions[1].delay == 900  # l'original reste intact pour l'annulation
