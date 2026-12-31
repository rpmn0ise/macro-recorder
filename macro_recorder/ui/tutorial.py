"""Tutoriel interactif : mise en évidence des vrais éléments, validation par l'action.

La macro d'entraînement reste en mémoire et la lecture est simulée dans la zone
d'entraînement : aucune macro de l'utilisateur n'est modifiée.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from PySide6.QtCore import QObject, QPoint, QRect, Qt, QTimer
from PySide6.QtGui import QColor, QCursor, QPainter, QPen, QRegion
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from ..i18n import tr
from ..core import model as m
from ..core.engine import now_ms
from ..core.events import InputEvent
from ..core.hotkeys import describe
from ..core.recorder import IDLE, Recorder, compact
from . import popup
from .practice import MENU_COLOR
from .theme import ACCENT


@dataclass
class Step:
    key: str  # textes dans i18n : {record} {play} {stop} {color} = touches configurées
    target: str = ""  # nom d'élément, voir Tutorial.widgets()
    until: Callable | None = None  # None : bouton « Suivant »
    interact: bool = True  # False : l'élément est montré mais pas cliquable
    enter: Callable | None = None
    also: str = ""  # second élément utilisable

    @property
    def title(self) -> str:
        return tr(f"tuto.{self.key}.title")

    @property
    def text(self) -> str:
        return tr(f"tuto.{self.key}.text")


@dataclass
class Chapter:
    key: str
    steps: list
    prepare: Callable | None = None

    @property
    def title(self) -> str:
        return tr(f"tuto.{self.key}.title")

    @property
    def summary(self) -> str:
        return tr(f"tuto.{self.key}.summary")


def _clicks(t) -> list:
    return [a for a in t.macro.actions if a.type == m.CLICK] if t.macro else []


def _sample(t) -> None:
    """Macro déjà prête pour les chapitres avancés."""
    t.create_macro()
    for name in ("1", "2"):
        point = t.zone.center(name)
        t.macro.actions.append(m.Action(m.CLICK, delay=600, x=point.x(), y=point.y()))


def _reset_zone(t) -> None:
    t.zone.reset()


def _recording(t) -> bool:
    return t.recorder.state != IDLE


def _stopped(t) -> bool:
    return not _recording(t) and bool(_clicks(t))


def _played(t) -> bool:
    return t.plays > t.mark


def _mark_plays(t) -> None:
    t.zone.reset()
    t.mark = t.plays


def _mark_delays(t) -> None:
    t.delays = [a.delay for a in t.macro.actions]


def _loop_forever(t) -> None:
    t.zone.reset()
    t.macro.repeat_forever = True
    t.window._show(t.macro)
    t.mark = t.stops


BASICS = Chapter("bases", [
    Step("bases.welcome"),
    Step("bases.create", "new", lambda t: t.macro is not None),
    Step("bases.record", "record", _recording),
    Step("bases.act", "practice", lambda t: len(_clicks(t)) + t.pending() >= 3),
    Step("bases.finish", "record", _stopped),
    Step("bases.list", "table", interact=False),
    Step("bases.replay", "play", _played, enter=_mark_plays, also="practice"),
    Step("bases.stop", "play", lambda t: t.stops > t.mark, enter=_loop_forever, also="stop"),
    Step("bases.delay", "table", lambda t: [a.delay for a in t.macro.actions] != t.delays,
         enter=_mark_delays),
    Step("bases.end"),
])

COLOR = Chapter("couleur", [
    Step("couleur.why"),
    Step("couleur.record", "record", _recording, enter=_reset_zone),
    Step("couleur.open", "practice", lambda t: not t.zone.buttons["ok"].isHidden()),
    Step("couleur.mark", "practice", lambda t: t.has_color()),
    Step("couleur.click", "practice", _stopped, also="record"),
    Step("couleur.check", "play", _played, enter=_mark_plays, also="practice"),
    Step("couleur.end"),
], prepare=lambda t: t.create_macro())

LOOPS = Chapter("boucles", [
    Step("boucles.select", "table", lambda t: len(t.window._selected()) >= 2),
    Step("boucles.create", "loop", lambda t: any(a.type == m.LOOP_START for a in t.macro.actions),
         also="table"),
    Step("boucles.check", "play", _played, enter=_mark_plays, also="practice"),
    Step("boucles.end"),
], prepare=_sample)

ORGANIZE = Chapter("rangement", [
    Step("rangement.star", "star", lambda t: t.macro.favorite),
    Step("rangement.folder", "menu", lambda t: bool(t.macro.folder)),
    Step("rangement.library", "library", interact=False),
], prepare=_sample)

SETTINGS = Chapter("parametres", [
    Step("parametres.open", "settings", lambda t: t.window.pages.currentWidget() is t.window.settings_host),
    Step("parametres.overview", "settings_page", interact=False),
    Step("parametres.back", "back", lambda t: t.window.pages.currentWidget() is t.window.editor),
], prepare=_sample)

CHAPTERS = [BASICS, COLOR, LOOPS, ORGANIZE, SETTINGS]


class Coach(QWidget):
    """Voile avec découpe sur l'élément à utiliser, et fiche d'instruction."""

    def __init__(self, root: QWidget, tutorial):
        super().__init__(root)
        self.tutorial = tutorial
        self.hole = QRect()
        self.extra = QRect()
        self.card = QFrame(self, objectName="coach")
        self.card.setFixedWidth(360)
        box = QVBoxLayout(self.card)
        box.setContentsMargins(20, 16, 20, 16)
        box.setSpacing(10)
        self.progress = QLabel(objectName="muted")
        self.title = QLabel(objectName="popupTitle", wordWrap=True)
        self.text = QLabel(wordWrap=True)
        self.text.setTextFormat(Qt.RichText)
        for w in (self.progress, self.title, self.text):
            box.addWidget(w)
        row = QHBoxLayout()
        self.quit = self._button(tr("coach.quit"), tutorial.end)
        self.restart = self._button(tr("coach.restart"), tutorial.restart)
        self.next = self._button(tr("coach.next"), tutorial.advance)
        self.next.setObjectName("accent")
        row.addWidget(self.quit)
        row.addWidget(self.restart)
        row.addStretch()
        row.addWidget(self.next)
        box.addLayout(row)

    def _button(self, text: str, slot) -> QPushButton:
        button = QPushButton(text)
        button.setFocusPolicy(Qt.NoFocus)
        button.clicked.connect(lambda _=False: slot())
        return button

    def place(self, hole: QRect, extra: QRect, interact: bool) -> None:
        self.setGeometry(self.parentWidget().rect())
        self.hole, self.extra = hole, extra
        self.card.layout().activate()
        height = self.card.layout().totalHeightForWidth(360)
        self.card.resize(360, height)
        self.card.move(self._card_position(hole.united(extra) if extra.isValid() else hole, height))
        mask = QRegion(self.rect())
        if interact:
            for rect in (hole, extra):
                if rect.isValid():
                    mask -= QRegion(rect)
            mask += QRegion(self.card.geometry())
        self.setMask(mask)
        self.update()

    def _card_position(self, hole: QRect, height: int) -> QPoint:
        area = self.rect().adjusted(12, 12, -12, -12)
        if not hole.isValid():
            return QPoint((self.width() - 360) // 2, (self.height() - height) // 2)
        x = max(area.left(), min(hole.center().x() - 180, area.right() - 360))
        y = max(area.top(), min(hole.center().y() - height // 2, area.bottom() - height))
        candidates = [QPoint(x, hole.bottom() + 16), QPoint(x, hole.top() - height - 16),
                      QPoint(hole.right() + 16, y), QPoint(hole.left() - 376, y)]
        for point in candidates:
            if area.contains(QRect(point.x(), point.y(), 360, height)):
                return point
        corners = [area.bottomLeft() - QPoint(0, height), area.topLeft(),
                   area.bottomRight() - QPoint(360, height), area.topRight() - QPoint(360, 0)]
        return min(corners, key=lambda p: _overlap(QRect(p.x(), p.y(), 360, height), hole))

    def paintEvent(self, _):
        painter = QPainter(self)
        shade = QRegion(self.rect())
        for rect in (self.hole, self.extra):
            if rect.isValid():
                shade -= QRegion(rect)
        painter.setClipRegion(shade)
        painter.fillRect(self.rect(), QColor(0, 0, 0, 165))
        painter.setClipping(False)
        painter.setPen(QPen(QColor(ACCENT), 3))
        for rect in (self.hole, self.extra):
            if rect.isValid():
                painter.drawRoundedRect(rect.adjusted(-1, -1, 1, 1), 8, 8)


def _overlap(a: QRect, b: QRect) -> int:
    r = a.intersected(b)
    return max(0, r.width()) * max(0, r.height())


class Tutorial(QObject):
    """Déroule un chapitre sur la fenêtre principale."""

    def __init__(self, window, chapter: Chapter):
        super().__init__(window)
        self.window, self.chapter = window, chapter
        self.zone = window.practice
        self.previous = window.current
        self.macro: m.Macro | None = None
        self.recorder = Recorder(record_moves=False)
        self.index = 0
        self.plays = self.stops = self.mark = 0
        self.delays: list = []
        self.queue: list = []
        self.playing = False
        self.clock = 0.0
        self._geometry = None
        self._scrolled = None
        self.coach = Coach(window.popup_root, self)
        self.play_timer = QTimer(self, singleShot=True)
        self.play_timer.timeout.connect(self._play_next)
        self.watch = QTimer(self, interval=120)
        self.watch.timeout.connect(self.tick)
        self.zone.clicked.connect(self._practice_click)

    # ------------------------------------------------------------ déroulement
    @property
    def step(self) -> Step:
        return self.chapter.steps[self.index]

    def start(self) -> None:
        self.zone.reset()
        self.zone.show()
        self.zone.show_menu_buttons(self.chapter is COLOR)
        self.window.show_editor()
        if self.chapter.prepare:
            self.chapter.prepare(self)
            self.window._show(self.macro)
        else:
            self.window._show(None)
        self.window._fill_library()
        self.coach.show()
        self._enter(0)
        self.watch.start()

    def _enter(self, index: int) -> None:
        self.index = index
        step = self.step
        if step.enter:
            step.enter(self)
        keys = {name: describe(b) for name, b in self.window.settings.hotkeys.items()}
        self.coach.progress.setText(f"{self.chapter.title.upper()}  ·  {index + 1} / {len(self.chapter.steps)}")
        self.coach.title.setText(step.title)
        self.coach.text.setText(step.text.format(**keys))
        last = index == len(self.chapter.steps) - 1
        self.coach.next.setVisible(step.until is None)
        self.coach.next.setText(tr("coach.done" if last else "coach.start" if index == 0 else "coach.next"))
        self.coach.quit.setText(tr("coach.skip" if index == 0 else "coach.quit"))
        self.coach.restart.setVisible(index > 0)
        self._geometry = None
        self.tick()

    def advance(self) -> None:
        if self.index + 1 < len(self.chapter.steps):
            self._enter(self.index + 1)
        else:
            self.window.complete_chapter(self.chapter.key)
            self.end()

    def tick(self) -> None:
        if popup.is_open(self.window):
            return
        until = self.step.until
        if until and until(self):
            if self.index + 1 == len(self.chapter.steps):
                self.advance()
            else:
                self._enter(self.index + 1)
            return
        layout = (self.index, self.window.scroll.widget().size().toTuple(),
                  self.window.scroll.viewport().size().toTuple())
        if self._scrolled != layout:  # petit écran : amener l'élément à l'écran
            self._scrolled = layout
            for name in (self.step.also, self.step.target):
                widget = self.widgets().get(name)
                if widget is not None and widget.isVisible():
                    self.window.scroll.ensureWidgetVisible(widget, 8, 8)
        hole, extra = self._rect(self.step.target), self._rect(self.step.also)
        geometry = (QRect(hole), QRect(extra), self.window.popup_root.rect())
        if geometry != self._geometry:
            self._geometry = geometry
            self.coach.place(hole, extra, self.step.interact)
        self.coach.raise_()

    def restart(self) -> None:
        self.window.start_tutorial(self.chapter.key)

    def end(self) -> None:
        """Referme le tutoriel et rend la fenêtre dans son état d'origine."""
        self.watch.stop()
        self.play_timer.stop()
        self.playing = False
        self.zone.clicked.disconnect(self._practice_click)
        self.zone.reset()
        self.zone.hide()
        self.coach.hide()
        self.coach.deleteLater()
        self.window.tutorial_closed(self)
        self.deleteLater()

    def widgets(self) -> dict:
        w = self.window
        return {"new": w.new_button, "record": w.record_button, "play": w.play_button,
                "stop": w.stop_button, "table": w.stack, "practice": self.zone, "loop": w.edit_buttons[3],
                "star": w.star, "menu": w.macro_menu, "library": w.list, "settings": w.settings_button,
                "settings_page": w.settings_host, "back": w.settings_back}

    def _rect(self, name: str) -> QRect:
        widget = self.widgets().get(name)
        if widget is None or not widget.isVisible():
            return QRect()
        top = widget.mapTo(self.window.popup_root, QPoint(0, 0))
        return QRect(top, widget.size()).adjusted(-4, -4, 4, 4)

    # ------------------------------------------------------------ actions simulées
    def create_macro(self) -> None:
        if self.macro is None:
            self.macro = m.Macro(name=tr("macro.training_name"))
            self.window._show(self.macro)
            self.window._fill_library(self.macro.id)

    def pending(self) -> int:
        return sum(a.type == m.CLICK for a in compact(self.recorder.snapshot())) if _recording(self) else 0

    def has_color(self) -> bool:
        return any(a.type == m.WAIT_COLOR for a in self.recorder.snapshot())

    def request(self, action: str) -> None:
        """Boutons et raccourcis pendant le tutoriel."""
        if popup.is_open(self.window):
            return
        if action == "record":
            self._toggle_record()
        elif action == "play":
            self._play()
        elif action == "stop":
            self._stop()
        elif action == "color":
            self._color()

    def _toggle_record(self) -> None:
        if self.playing or self.macro is None:
            return
        if _recording(self):
            actions = self.recorder.stop(now_ms())
            if actions:
                self.macro.actions = actions
        else:
            self.zone.reset()
            self.recorder.start(now_ms())
        self.window._show(self.macro)

    def _practice_click(self, name: str, point: QPoint) -> None:
        if not _recording(self):
            return
        now = now_ms()
        for t, down in ((now - 1, True), (now, False)):
            self.recorder.feed(InputEvent("button", t, x=point.x(), y=point.y(), button="left", down=down))

    def _color(self) -> None:
        if not _recording(self) or self.zone.buttons["ok"].isHidden():
            return
        point = self.zone.mapFromGlobal(QCursor.pos())
        if not self.zone.rect().contains(point):
            point = self.zone.center("ok")
        color = int(MENU_COLOR[1:], 16)
        self.recorder.add(now_ms(), m.Action(m.WAIT_COLOR, x=point.x(), y=point.y(), color=color))

    def _play(self) -> None:
        if self.playing or _recording(self) or not self.macro or not self.macro.actions:
            return
        self.zone.reset()
        self.queue = _unroll(self.macro.actions)
        self.playing = True
        self.window._update_controls()
        self._schedule()

    def _schedule(self) -> None:
        delay = self.queue[0].delay if self.queue else 400
        self.play_timer.start(max(250, min(delay, 1500)))

    def _play_next(self) -> None:
        if not self.queue:
            if self.macro.repeat_forever:
                self.queue = _unroll(self.macro.actions)
                self._schedule()
                return
            self.playing = False
            self.plays += 1
            self.zone.ghost.hide()
            self.window._update_controls()
            return
        action = self.queue[0]
        if action.type == m.WAIT_COLOR and self.zone.buttons["ok"].isHidden():
            self.play_timer.start(100)
            return
        self.queue.pop(0)
        if action.type == m.CLICK:
            self.zone.replay_click(action.x, action.y)
        self._schedule()

    def _stop(self) -> None:
        if _recording(self):
            self._toggle_record()
        elif self.playing:
            self.play_timer.stop()
            self.playing = False
            self.queue = []
            self.stops += 1
            if self.macro:
                self.macro.repeat_forever = False
            self.zone.reset()
            self.window._show(self.macro)


def _unroll(actions: list, limit: int = 500) -> list:
    """Développe les répétitions pour la lecture simulée."""
    out: list = []
    stack: list = []  # (début, passages restants)
    i = 0
    while i < len(actions) and len(out) < limit:
        action = actions[i]
        if action.type == m.LOOP_START:
            stack.append([i, min(action.times, 20)])
        elif action.type == m.LOOP_END and stack:
            stack[-1][1] -= 1
            if stack[-1][1] > 0:
                i = stack[-1][0]
            else:
                stack.pop()
        else:
            out.append(action)
        i += 1
    return out

