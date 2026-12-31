"""Garde-fou : la documentation du dépôt suit la version du logiciel."""
import re
from pathlib import Path

import pytest

from macro_recorder import __version__

ROOT = Path(__file__).resolve().parent.parent
READMES = ("README.md", "README.fr.md")


def read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


@pytest.mark.parametrize("name", READMES)
def test_readme_matches_version_and_images_exist(name):
    text = read(name)
    assert f"badge/version-{__version__}-" in text
    images = re.findall(r'src="(docs/[^"]+)"', text)
    assert images and all((ROOT / image).is_file() for image in images)


def test_changelog_has_current_version():
    assert f"## {__version__}" in read("CHANGELOG.md")
