"""Journal local des erreurs (jamais les touches ni le contenu des macros)."""
from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOG_NAME = "macro-recorder.log"
log = logging.getLogger("macro_recorder")


def setup(directory: Path) -> Path:
    path = Path(directory) / LOG_NAME
    try:
        handler = RotatingFileHandler(path, maxBytes=500_000, backupCount=2, encoding="utf-8", delay=True)
    except OSError:
        return path
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    log.addHandler(handler)
    log.setLevel(logging.INFO)
    return path
