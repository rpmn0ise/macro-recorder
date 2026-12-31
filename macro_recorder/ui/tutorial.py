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
    title: str
    text: str  # {record} {play} {stop} {color} : touches configurées
    target: str = ""  # nom d'élément, voir Tutorial.widgets()
    until: Callable | None = None  # None : bouton « Suivant »
    interact: bool = True  # False : l'élément est montré mais pas cliquable
    enter: Callable | None = None
    also: str = ""  # second élément utilisable


@dataclass
class Chapter:
    key: str
    title: str
    summary: str
    steps: list
    prepare: Callable | None = None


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


BASICS = Chapter("bases", "Prise en main", "Créer, enregistrer, rejouer, arrêter et ajuster une macro.", [
    Step("Bienvenue dans Macro Recorder",
         "Cette formation présente les fonctions essentielles. Elle dure environ trois minutes.<br><br>"
         "Elle utilise une macro d'entraînement qui n'est pas enregistrée dans votre bibliothèque. "
         "Vous pouvez la quitter à tout moment et la reprendre depuis le guide d'utilisation."),
    Step("Créer une macro", "Cliquer sur <b>Nouvelle macro</b>.", "new", lambda t: t.macro is not None),
    Step("Démarrer l'enregistrement", "Cliquer sur <b>Enregistrer</b>, ou appuyer sur <b>{record}</b>.",
         "record", _recording),
    Step("Effectuer les actions",
         "Dans la zone d'entraînement, cliquer sur les boutons <b>1</b>, <b>2</b> puis <b>3</b>.<br>"
         "Le délai entre chaque clic est mesuré.", "practice", lambda t: len(_clicks(t)) + t.pending() >= 3),
    Step("Terminer l'enregistrement", "Cliquer sur <b>Terminer</b>, ou appuyer sur <b>{record}</b>.",
         "record", _stopped),
    Step("La liste des actions",
         "Chaque ligne indique l'instant, le délai qui précède et l'action effectuée. "
         "La macro est sauvegardée automatiquement.", "table", interact=False),
    Step("Rejouer la macro", "Cliquer sur <b>Lecture</b>, ou appuyer sur <b>{play}</b>. "
         "Observer le curseur dans la zone d'entraînement.", "play", _played, enter=_mark_plays,
         also="practice"),
    Step("Arrêt d'urgence",
         "La macro peut se répéter sans fin. Cliquer sur <b>Lecture</b>, puis l'interrompre avec "
         "<b>Arrêter</b> ou la touche <b>{stop}</b>.<br>Cette touche fonctionne depuis n'importe quel "
         "programme.", "play", lambda t: t.stops > t.mark, enter=_loop_forever, also="stop"),
    Step("Ajuster un délai",
         "<b>Double-cliquer</b> sur une valeur de la colonne « Délai avant », saisir un autre nombre, "
         "puis valider avec Entrée.", "table",
         lambda t: [a.delay for a in t.macro.actions] != t.delays, enter=_mark_delays),
    Step("Formation terminée",
         "Les fonctions essentielles sont acquises.<br><br>Des chapitres complémentaires (attente de "
         "couleur, répétitions, rangement, paramètres) sont disponibles dans le "
         "<b>Guide d'utilisation</b>."),
])

COLOR = Chapter("couleur", "Attendre une couleur", "Ne cliquer qu'une fois le menu réellement affiché.", [
    Step("Pourquoi attendre une couleur",
         "Un menu peut mettre plus ou moins de temps à s'ouvrir. Au lieu d'un délai fixe, la macro peut "
         "attendre qu'une couleur précise apparaisse à l'écran."),
    Step("Démarrer l'enregistrement", "Cliquer sur <b>Enregistrer</b>, ou appuyer sur <b>{record}</b>.",
         "record", _recording, enter=_reset_zone),
    Step("Ouvrir le menu", "Cliquer sur <b>Ouvrir le menu</b> et patienter jusqu'à l'apparition du bouton "
         "<b>Valider</b>.", "practice", lambda t: not t.zone.buttons["ok"].isHidden()),
    Step("Marquer la couleur",
         "Placer la souris sur le bouton vert <b>Valider</b>, sans cliquer, puis appuyer sur "
         "<b>{color}</b>.", "practice", lambda t: t.has_color()),
    Step("Cliquer et terminer",
         "Cliquer sur <b>Valider</b>, puis terminer avec <b>{record}</b> ou le bouton <b>Terminer</b>.",
         "practice", _stopped, also="record"),
    Step("Vérifier en lecture",
         "Cliquer sur <b>Lecture</b>. La macro attend l'apparition du bouton vert avant de cliquer.",
         "play", _played, enter=_mark_plays, also="practice"),
    Step("Chapitre terminé",
         "Sur un écran réel, choisir un point dont la couleur n'existe que lorsque le menu est ouvert."),
], prepare=lambda t: t.create_macro())

LOOPS = Chapter("boucles", "Répéter des actions", "Créer un bloc répété à l'intérieur d'une macro.", [
    Step("Sélectionner les lignes",
         "Cliquer sur la première ligne, puis, en maintenant <b>Maj</b>, sur la dernière.", "table",
         lambda t: len(t.window._selected()) >= 2),
    Step("Créer la répétition", "Cliquer sur <b>Répéter…</b>, indiquer le nombre de passages et valider.",
         "loop", lambda t: any(a.type == m.LOOP_START for a in t.macro.actions), also="table"),
    Step("Vérifier en lecture", "Cliquer sur <b>Lecture</b> et observer le bloc se répéter.",
         "play", _played, enter=_mark_plays, also="practice"),
    Step("Chapitre terminé",
         "Les réglages de répétition situés sous la liste répètent, eux, la macro entière."),
], prepare=_sample)

ORGANIZE = Chapter("rangement", "Ranger ses macros", "Favoris et dossiers.", [
    Step("Ajouter aux favoris", "Cliquer sur l'étoile située à gauche du nom.", "star",
         lambda t: t.macro.favorite),
    Step("Créer un dossier",
         "Ouvrir <b>Macro ▾</b>, choisir <b>Ranger dans un dossier…</b>, saisir un nom et valider.",
         "menu", lambda t: bool(t.macro.folder)),
    Step("La bibliothèque",
         "La macro apparaît dans les favoris. La recherche porte sur le nom, la description et le "
         "dossier. Le menu <b>Bibliothèque</b> permet la sauvegarde complète.", "library", interact=False),
], prepare=_sample)

SETTINGS = Chapter("parametres", "Paramètres", "Raccourcis, enregistrement, lecture et confort.", [
    Step("Ouvrir les paramètres", "Cliquer sur <b>Paramètres</b>.", "settings",
         lambda t: t.window.pages.currentWidget() is t.window.settings_host),
    Step("Vue d'ensemble",
         "<b>Raccourcis</b> : touches globales.<br><b>Enregistrement</b> : déplacements, caméra des jeux, "
         "compte à rebours.<br><b>Lecture et cible</b> : programme visé.<br><b>Confort</b> : sons, "
         "mini-barre, icône près de l'horloge.<br><br>Aucune modification n'est appliquée pendant la "
         "formation.", "settings_page", interact=False),
    Step("Revenir aux macros", "Cliquer sur <b>Retour aux macros</b>.", "back",
         lambda t: t.window.pages.currentWidget() is t.window.editor),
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
        self.quit = self._button("Quitter", tutorial.end)
        self.restart = self._button("Recommencer", tutorial.restart)
        self.next = self._button("Suivant", tutorial.advance)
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
        self.coach.next.setText("Terminer" if last else "Commencer" if index == 0
                                else "Suivant")
        self.coach.quit.setText("Passer" if index == 0 else "Quitter")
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
            self.macro = m.Macro(name="Macro d'entraînement")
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

