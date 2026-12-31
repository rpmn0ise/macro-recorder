"""Tutoriel interactif : chaque chapitre est parcouru avec les vrais boutons."""
import pytest

pytest.importorskip("PySide6")
from PySide6.QtWidgets import QApplication  # noqa: E402

from fakes import FakeBackend  # noqa: E402
from macro_recorder.core import model as m  # noqa: E402
from macro_recorder.core.engine import Engine  # noqa: E402
from macro_recorder.core.events import InputEvent  # noqa: E402
from macro_recorder.core.player import Player  # noqa: E402
from macro_recorder.core.settings import Settings  # noqa: E402
from macro_recorder.core.storage import MacroStore  # noqa: E402
from macro_recorder.ui import popup  # noqa: E402
from macro_recorder.ui.main_window import Bridge, MainWindow  # noqa: E402


@pytest.fixture
def window(tmp_path, monkeypatch):
    app = QApplication.instance() or QApplication([])
    bridge = Bridge()
    engine = Engine(FakeBackend(), Settings(sounds=False), Player(FakeBackend()), bridge.request.emit)
    store = MacroStore(tmp_path / "macros")
    store.save(m.Macro(name="Perso", actions=[m.Action(m.CLICK, x=1, y=1)]))
    w = MainWindow(engine, store, bridge, tmp_path)
    w.show()
    monkeypatch.setattr(popup, "get_int", lambda *a: (3, True))
    monkeypatch.setattr(popup, "get_folder", lambda *a: ("Essais", True))
    yield w
    w.close()
    app.processEvents()


def finish_playback(t):
    for _ in range(200):
        if not t.playing:
            return
        if t.zone.menu_timer.isActive():
            t.zone.menu_timer.stop()
            t.zone.buttons["ok"].show()
        t._play_next()
        QApplication.processEvents()
    raise AssertionError("lecture sans fin")


def files(w):
    return sorted(p.name for p in w.store.directory.glob("*.json"))


def at(w, title):
    w.tutorial.tick()
    assert w.tutorial.step.title == title, w.tutorial.step.title


def test_basics_from_start_to_end(window):
    w = window
    before, mine = files(w), w.current
    w.start_tutorial()
    assert w.engine.training and w.practice.isVisible() and w.settings.tutorial_seen
    w.tutorial.coach.next.click()
    at(w, "Créer une macro")
    w.new_button.click()
    at(w, "Démarrer l'enregistrement")
    w.on_request("record")
    at(w, "Effectuer les actions")
    for name in "123":
        w.practice.buttons[name].click()
    at(w, "Terminer l'enregistrement")
    w.record_button.click()
    at(w, "La liste des actions")
    assert [a.type for a in w.tutorial.macro.actions] == [m.CLICK] * 3
    w.tutorial.coach.next.click()
    at(w, "Rejouer la macro")
    w.play_button.click()
    finish_playback(w.tutorial)
    at(w, "Arrêt d'urgence")
    w.play_button.click()
    w.on_request("stop")
    at(w, "Ajuster un délai")
    w._delay_edited(0, 1234)
    QApplication.processEvents()
    at(w, "Formation terminée")
    w.tutorial.coach.next.click()
    assert w.tutorial is None and not w.engine.training and not w.practice.isVisible()
    assert w.current is mine and files(w) == before and "bases" in w.settings.tutorial_done


def test_color_chapter(window):
    w = window
    w.start_tutorial("couleur")
    w.tutorial.advance()
    w.on_request("record")
    at(w, "Ouvrir le menu")
    w.practice.buttons["menu"].click()
    w.practice.menu_timer.stop()
    w.practice.buttons["ok"].show()
    at(w, "Marquer la couleur")
    w.on_request("color")
    at(w, "Cliquer et terminer")
    w.practice.buttons["ok"].click()
    w.on_request("record")
    at(w, "Vérifier en lecture")
    assert m.WAIT_COLOR in [a.type for a in w.tutorial.macro.actions]
    w.play_button.click()
    finish_playback(w.tutorial)
    at(w, "Chapitre terminé")


def test_loops_organize_and_settings_chapters(window):
    w = window
    before = files(w)
    w.start_tutorial("boucles")
    w.table.selectAll()
    at(w, "Créer la répétition")
    w.wrap_loop()
    at(w, "Vérifier en lecture")
    w.play_button.click()
    finish_playback(w.tutorial)
    at(w, "Chapitre terminé")
    assert w.practice.hits == ["1", "2"] * 3
    w.tutorial.advance()

    w.start_tutorial("rangement")
    w.star.click()
    at(w, "Créer un dossier")
    w.set_folder()
    at(w, "La bibliothèque")
    w.delete_macro()  # ignoré pendant la formation
    w.tutorial.advance()
    assert w.tutorial is None

    w.start_tutorial("parametres")
    w.settings_button.click()
    at(w, "Vue d'ensemble")
    w.tutorial.advance()
    w.settings_back.click()
    w.tutorial.tick()
    QApplication.processEvents()
    assert w.tutorial is None
    assert files(w) == before and set(w.settings.tutorial_done) == {"boucles", "rangement", "parametres"}


def test_quit_and_guide_entry_and_hotkeys(window):
    w = window
    w.open_guide()
    w.guide_page.tutorial_buttons["bases"].click()
    assert w.tutorial is not None
    sent = []
    w.engine.request = sent.append
    for vk in (0x75, 0x79):  # F6 et F10 : interceptés, rien de réel
        assert w.engine.on_event(InputEvent("key", 0, down=True, vk=vk))
    assert sent == ["record", "color"] and w.engine.recorder.state == "idle"
    w.tutorial.coach.quit.click()
    assert w.tutorial is None and w.current.name == "Perso"


def test_tutorial_settings_persist(tmp_path):
    Settings(tutorial_seen=True, tutorial_done=["bases"]).save(tmp_path / "s.json")
    loaded = Settings.load(tmp_path / "s.json")
    assert loaded.tutorial_seen and loaded.tutorial_done == ["bases"]
