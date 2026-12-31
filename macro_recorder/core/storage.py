"""Sauvegarde JSON : écriture atomique, copie .bak, corbeille, import/export."""
from __future__ import annotations

import json
import os
import tempfile
import time
import uuid
import zipfile
from pathlib import Path

from ..i18n import tr
from .model import Macro, MacroError

MAX_FILE_BYTES = 100 * 1024 * 1024


def atomic_write_json(path: Path, data: dict, backup: bool = True) -> None:
    """Un arrêt brutal laisse l'ancien fichier ou le nouveau, jamais un fichier tronqué."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", suffix=".json", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, separators=(",", ":"))
            handle.flush()
            os.fsync(handle.fileno())
        if backup and path.exists():
            try:
                read_json(path)  # ne jamais écraser un bon .bak par un fichier abîmé
                os.replace(path, path.with_suffix(".bak"))
            except MacroError:
                pass
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def read_json(path: Path) -> dict:
    try:
        if Path(path).stat().st_size > MAX_FILE_BYTES:
            raise MacroError(tr("error.too_big"))
        with open(path, encoding="utf-8-sig") as handle:
            return json.load(handle)
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise MacroError(tr("error.read", error=exc)) from exc


class MacroStore:
    def __init__(self, directory: Path):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.errors: list[str] = []

    def path_of(self, macro_id: str) -> Path:
        return self.directory / f"{macro_id}.json"

    def load_all(self) -> list[Macro]:
        self.errors = []
        stems = {p.stem for p in self.directory.glob("*.json") if not p.name.startswith(".")}
        stems |= {p.stem for p in self.directory.glob("*.bak")}
        macros = []
        for stem in stems:
            path = self.path_of(stem)
            macro = None
            for candidate in (path, path.with_suffix(".bak")):
                if not candidate.exists():
                    continue
                try:
                    macro = Macro.from_dict(read_json(candidate))
                    if candidate.suffix == ".bak":
                        self.errors.append(tr("error.restored_bak", name=path.name))
                    break
                except MacroError as exc:
                    self.errors.append(f"{candidate.name} : {exc}")
            if macro:
                macro.id = stem
                macros.append(macro)
        return sorted(macros, key=lambda m: m.name.lower())

    def save(self, macro: Macro) -> None:
        macro.modified = time.time()
        atomic_write_json(self.path_of(macro.id), macro.to_dict())

    def delete(self, macro_id: str) -> None:
        """Déplace dans corbeille/ plutôt que d'effacer."""
        trash = self.directory / "corbeille"
        trash.mkdir(exist_ok=True)
        path = self.path_of(macro_id)
        if path.exists():
            os.replace(path, trash / path.name)
        path.with_suffix(".bak").unlink(missing_ok=True)

    def duplicate(self, macro: Macro) -> Macro:
        copy = Macro.from_dict(macro.to_dict())
        copy.id = uuid.uuid4().hex
        copy.name = tr("macro.copy_name", name=macro.name)[:120]
        copy.created = time.time()
        self.save(copy)
        return copy

    def export(self, macro: Macro, destination: Path) -> None:
        atomic_write_json(Path(destination), macro.to_dict(), backup=False)

    def import_file(self, source: Path) -> Macro:
        macro = Macro.from_dict(read_json(source))
        macro.id = uuid.uuid4().hex
        self.save(macro)
        return macro

    # --- corbeille ---
    def trash_list(self) -> list:
        macros = []
        for path in (self.directory / "corbeille").glob("*.json"):
            try:
                macro = Macro.from_dict(read_json(path))
            except MacroError:
                continue
            macro.id = path.stem
            macros.append(macro)
        return sorted(macros, key=lambda m: m.name.lower())

    def restore_from_trash(self, macro_id: str) -> None:
        source = self.directory / "corbeille" / f"{macro_id}.json"
        target = self.path_of(macro_id)
        if target.exists():
            raise MacroError(tr("error.id_exists"))
        os.replace(source, target)

    # --- sauvegarde complète ---
    def backup(self, destination: Path) -> int:
        macros = self.load_all()
        destination = Path(destination)
        partial = destination.with_name(destination.name + ".part")
        try:
            with zipfile.ZipFile(partial, "w", zipfile.ZIP_DEFLATED) as archive:
                for macro in macros:
                    archive.writestr(f"macros/{macro.id}.json",
                                     json.dumps(macro.to_dict(), ensure_ascii=False))
            os.replace(partial, destination)
        finally:
            partial.unlink(missing_ok=True)
        return len(macros)

    def restore(self, source: Path) -> tuple[int, int]:
        """Ajoute les macros d'une sauvegarde sans rien écraser. Renvoie (ajoutées, identiques)."""
        incoming = []
        try:
            with zipfile.ZipFile(source) as archive:
                total = 0
                for info in archive.infolist():
                    if not (info.filename.startswith("macros/") and info.filename.endswith(".json")):
                        continue  # rien n'est extrait tel quel sur le disque
                    total += info.file_size
                    if total > MAX_FILE_BYTES or len(incoming) >= 5000:
                        raise MacroError(tr("error.backup_big"))
                    incoming.append(Macro.from_dict(json.loads(archive.read(info).decode("utf-8"))))
        except (OSError, zipfile.BadZipFile, UnicodeError, ValueError, RecursionError) as exc:
            raise MacroError(tr("error.backup_bad", error=exc)) from exc
        existing = {x.id: x for x in self.load_all()}
        renamed, to_save, identical = {}, [], 0
        for macro in incoming:
            current = existing.get(macro.id)
            if current:
                if current.actions == macro.actions and current.name == macro.name:
                    identical += 1
                    continue
                renamed[macro.id] = uuid.uuid4().hex
                macro.id, macro.hotkey = renamed[macro.id], None
                macro.name = tr("macro.restored_name", name=macro.name)[:120]
            to_save.append(macro)
        for macro in to_save:
            for action in macro.actions:  # les appels entre macros restaurées restent justes
                action.macro_id = renamed.get(action.macro_id, action.macro_id)
            self.save(macro)
        return len(to_save), identical
