"""Traductions : tables cohérentes, aucune clé oubliée, aucun texte d'interface codé en dur."""
import ast
import re
import string
from pathlib import Path

import pytest

from macro_recorder import i18n
from macro_recorder.i18n import en, fr, tr

PACKAGE = Path(i18n.__file__).resolve().parent.parent
SOURCES = [p for p in PACKAGE.rglob("*.py") if p.parent.name != "i18n"]


@pytest.fixture(autouse=True)
def french():
    yield
    i18n.set_language("fr")


def fields(text):
    return sorted(name for _, name, _, _ in string.Formatter().parse(text) if name)


def test_both_languages_have_the_same_keys_and_placeholders():
    assert fr.STRINGS.keys() == en.STRINGS.keys()
    for key, text in fr.STRINGS.items():
        assert fields(text) == fields(en.STRINGS[key]), key


def test_every_literal_key_exists():
    for path in SOURCES:
        for key in re.findall(r'\b(?:tr|Message)\("([a-z_0-9.]+)"[,)]', path.read_text(encoding="utf-8")):
            assert key in fr.STRINGS, f"{path.name} : {key}"


def test_missing_translation_falls_back_to_french(monkeypatch):
    i18n.set_language("en")
    monkeypatch.delitem(en.STRINGS, "status.ready")
    assert tr("status.ready") == "Prêt"
    i18n.set_language("de")
    assert i18n.language() == "fr"


def test_no_hardcoded_french_in_the_code():
    """Les chaînes accentuées hors i18n ne sont tolérées que dans les docstrings et le journal."""
    for path in SOURCES:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        allowed = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
                allowed.add(node.value)
            elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                  and getattr(node.func.value, "attr", getattr(node.func.value, "id", "")) == "log"):
                allowed.update(ast.walk(node))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and node not in allowed:
                assert not re.search("[éèêàçùîôÉÈÀ]", node.value), f"{path.name}:{node.lineno} {node.value!r}"
