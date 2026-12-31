"""Modèle de données d'une macro et validation du format JSON."""
from __future__ import annotations

import time
import uuid
from dataclasses import asdict, dataclass, field

FORMAT_VERSION = 1
MAX_ACTIONS = 500_000
MAX_DELAY_MS = 24 * 3600 * 1000

MOVE, MOVE_REL, MOUSE_DOWN, MOUSE_UP, CLICK = "move", "move_rel", "mouse_down", "mouse_up", "click"
KEY_DOWN, KEY_UP, KEY_TAP, SCROLL, WAIT = "key_down", "key_up", "key_tap", "scroll", "wait"
WAIT_COLOR, LOOP_START, LOOP_END, RUN_MACRO = "wait_color", "loop_start", "loop_end", "run_macro"

TYPES = (MOVE, MOVE_REL, MOUSE_DOWN, MOUSE_UP, CLICK, KEY_DOWN, KEY_UP, KEY_TAP, SCROLL, WAIT,
         WAIT_COLOR, LOOP_START, LOOP_END, RUN_MACRO)
MOUSE_TYPES = (MOUSE_DOWN, MOUSE_UP, CLICK)
KEY_TYPES = (KEY_DOWN, KEY_UP, KEY_TAP)
BUTTONS = ("left", "right", "middle", "x1", "x2")
BUTTON_LABELS = {"left": "gauche", "right": "droit", "middle": "milieu",
                 "x1": "latéral 1", "x2": "latéral 2"}


class MacroError(ValueError):
    """Fichier ou donnée de macro invalide."""


@dataclass
class Action:
    """Une étape. `delay` = attente avant l'action, `hold` = durée d'appui (click/key_tap)."""

    type: str
    delay: int = 0
    x: int = 0
    y: int = 0
    dx: int = 0
    dy: int = 0
    button: str = "left"
    vk: int = 0
    scan: int = 0
    ext: bool = False
    name: str = ""
    hold: int = 0
    amount: int = 0
    horizontal: bool = False
    color: int = 0  # 0xRRGGBB
    tolerance: int = 20
    timeout: int = 10_000
    keep_going: bool = False  # continuer si la couleur n'apparaît pas
    times: int = 2
    macro_id: str = ""

    def fields(self) -> tuple:
        """Champs utiles selon le type (les seuls écrits dans le JSON)."""
        key = ("vk", "scan", "ext", "name")
        return {
            MOVE: ("x", "y"),
            MOVE_REL: ("dx", "dy"),
            MOUSE_DOWN: ("button", "x", "y"),
            MOUSE_UP: ("button", "x", "y"),
            CLICK: ("button", "x", "y", "hold"),
            KEY_DOWN: key,
            KEY_UP: key,
            KEY_TAP: key + ("hold",),
            SCROLL: ("x", "y", "amount", "horizontal"),
            WAIT: (),
            WAIT_COLOR: ("x", "y", "color", "tolerance", "timeout", "keep_going"),
            LOOP_START: ("times",),
            LOOP_END: (),
            RUN_MACRO: ("macro_id", "name", "times"),
        }[self.type]

    def to_dict(self) -> dict:
        full = asdict(self)
        return {k: full[k] for k in ("type", "delay") + self.fields()}

    @classmethod
    def from_dict(cls, data: object) -> "Action":
        if not isinstance(data, dict) or data.get("type") not in TYPES:
            raise MacroError("action inconnue ou mal formée")
        action = cls(type=data["type"])
        limits = {"delay": (0, MAX_DELAY_MS), "hold": (0, MAX_DELAY_MS),
                  "x": (-100_000, 100_000), "y": (-100_000, 100_000),
                  "dx": (-100_000, 100_000), "dy": (-100_000, 100_000),
                  "color": (0, 0xFFFFFF), "tolerance": (0, 255), "timeout": (0, MAX_DELAY_MS),
                  "times": (1, 1_000_000), "vk": (0, 255), "scan": (0, 0xFFFF), "amount": (-120_000, 120_000)}
        for key in ("delay",) + action.fields():
            if key not in data:
                continue
            value = data[key]
            if key in limits:
                low, high = limits[key]
                if type(value) is not int or not low <= value <= high:
                    raise MacroError(f"valeur invalide pour « {key} »")
            elif key in ("ext", "horizontal", "keep_going"):
                if type(value) is not bool:
                    raise MacroError(f"valeur invalide pour « {key} »")
            elif key == "button":
                if value not in BUTTONS:
                    raise MacroError("bouton de souris inconnu")
            elif not isinstance(value, str) or len(value) > 120:
                raise MacroError("texte d'action invalide")
            setattr(action, key, value)
        if action.type in KEY_TYPES and not (action.vk or action.scan):
            raise MacroError("touche non définie")
        return action

    def label(self) -> str:
        button = BUTTON_LABELS.get(self.button, self.button)
        key = self.name or f"VK {self.vk}"
        held = f"  · maintenu {self.hold} ms" if self.hold >= 300 else ""
        if self.type == MOVE:
            return f"Déplacement ({self.x}, {self.y})"
        if self.type == MOVE_REL:
            return f"Mouvement relatif ({self.dx:+}, {self.dy:+})"
        if self.type == CLICK:
            return f"Clic {button} ({self.x}, {self.y}){held}"
        if self.type == MOUSE_DOWN:
            return f"Enfoncer clic {button} ({self.x}, {self.y})"
        if self.type == MOUSE_UP:
            return f"Relâcher clic {button} ({self.x}, {self.y})"
        if self.type == KEY_TAP:
            return f"Touche {key}{held}"
        if self.type == KEY_DOWN:
            return f"Enfoncer {key}"
        if self.type == KEY_UP:
            return f"Relâcher {key}"
        if self.type == SCROLL:
            axis = "horizontale " if self.horizontal else ""
            return f"Molette {axis}{self.amount / 120:+g}"
        if self.type == WAIT_COLOR:
            after = "puis continuer" if self.keep_going else "sinon arrêt"
            return (f"Attendre la couleur #{self.color:06X} en ({self.x}, {self.y})"
                    f"  · {self.timeout / 1000:g} s, {after}")
        if self.type == LOOP_START:
            return f"Répéter × {self.times}"
        if self.type == LOOP_END:
            return "Fin de la répétition"
        if self.type == RUN_MACRO:
            return f"Lancer « {self.name or 'macro ?'} » × {self.times}"
        return "Attendre"


@dataclass
class Macro:
    name: str = "Nouvelle macro"
    description: str = ""
    actions: list = field(default_factory=list)
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    created: float = field(default_factory=time.time)
    modified: float = field(default_factory=time.time)
    repeat_count: int = 1
    repeat_forever: bool = False
    repeat_delay_ms: int = 500
    speed: float = 1.0
    window: dict | None = None  # zone cliente de la fenêtre cible à l'enregistrement
    window_process: str = ""  # processus auquel appartient cette zone
    folder: str = ""
    favorite: bool = False
    hotkey: dict | None = None
    last_used: float = 0.0

    def duration_ms(self) -> int:
        """Durée nominale, boucles comprises (hors sous-macros et attentes de couleur)."""
        totals, times = [0], []
        for a in self.actions:
            totals[-1] += a.delay + a.hold
            if a.type == LOOP_START:
                totals.append(0)
                times.append(a.times)
            elif a.type == LOOP_END and times:
                inner = totals.pop()
                totals[-1] += inner * times.pop()
        while times:
            inner = totals.pop()
            totals[-1] += inner * times.pop()
        return totals[0]

    def to_dict(self) -> dict:
        return {
            "format": FORMAT_VERSION,
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "created": self.created,
            "modified": self.modified,
            "repeat_count": self.repeat_count,
            "repeat_forever": self.repeat_forever,
            "repeat_delay_ms": self.repeat_delay_ms,
            "speed": self.speed,
            "window": self.window,
            "window_process": self.window_process,
            "folder": self.folder,
            "favorite": self.favorite,
            "hotkey": self.hotkey,
            "last_used": self.last_used,
            "actions": [a.to_dict() for a in self.actions],
        }

    @classmethod
    def from_dict(cls, data: object) -> "Macro":
        if not isinstance(data, dict) or data.get("format") != FORMAT_VERSION:
            raise MacroError("format de macro non reconnu")
        actions = data.get("actions")
        if not isinstance(actions, list) or len(actions) > MAX_ACTIONS:
            raise MacroError("liste d'actions invalide")
        try:
            window = data.get("window")
            if window is not None:
                window = {k: int(window[k]) for k in ("x", "y", "w", "h")}
            macro_id = str(data.get("id", ""))
            if len(macro_id) != 32 or any(c not in "0123456789abcdef" for c in macro_id):
                macro_id = uuid.uuid4().hex  # jamais de chemin arbitraire depuis un import
            return cls(
                name=str(data.get("name", "Sans nom"))[:120],
                description=str(data.get("description", ""))[:2000],
                actions=[Action.from_dict(a) for a in actions],
                id=macro_id,
                created=float(data.get("created", time.time())),
                modified=float(data.get("modified", time.time())),
                repeat_count=max(1, min(1_000_000, int(data.get("repeat_count", 1)))),
                repeat_forever=data.get("repeat_forever") is True,
                repeat_delay_ms=max(0, min(MAX_DELAY_MS, int(data.get("repeat_delay_ms", 500)))),
                speed=max(0.1, min(10.0, float(data.get("speed", 1.0)))),
                window=window,
                window_process=str(data.get("window_process", ""))[:260],
                folder=str(data.get("folder", "")).strip()[:60],
                favorite=data.get("favorite") is True,
                hotkey=_clean_hotkey(data.get("hotkey")),
                last_used=float(data.get("last_used", 0.0)),
            )
        except (TypeError, KeyError, ValueError, OverflowError) as exc:
            raise MacroError(f"macro invalide : {exc}") from exc


def _clean_hotkey(value) -> dict | None:
    if (isinstance(value, dict) and type(value.get("vk")) is int and 0 < value["vk"] < 256
            and isinstance(value.get("mods"), list) and isinstance(value.get("name"), str)
            and all(x in ("ctrl", "alt", "shift", "win") for x in value["mods"])):
        return {"vk": value["vk"], "mods": list(value["mods"]), "name": value["name"][:40]}
    return None


def accelerate(actions: list, repeat_ms: int = 180, change_ms: int = 600,
               radius: int = 30, keep_from_ms: int = 2000) -> list:
    """Raccourcit les attentes sans jamais les allonger.

    Clic au même endroit que le précédent : `repeat_ms`. Clic ailleurs (un menu a pu
    s'ouvrir) : `change_ms`. Les longues attentes (chargements), les « Attendre », les
    attentes de couleur, la caméra et les glisser-déposer restent tels quels.
    """
    result, held, keys, last = [], set(), set(), None
    for action in actions:
        if action.type == MOVE and not held:
            continue
        new = Action(**asdict(action))
        # tant qu'une touche ou un bouton est enfoncé, le délai est une durée d'appui : intact
        if not held and not keys and new.type not in (WAIT, WAIT_COLOR, MOVE, MOVE_REL) and new.delay < keep_from_ms:
            cap = repeat_ms
            if new.type in (CLICK, MOUSE_DOWN):
                near = last and abs(new.x - last[0]) <= radius and abs(new.y - last[1]) <= radius
                cap = repeat_ms if near else change_ms
            new.delay = min(new.delay, cap)
        if new.type in (CLICK, MOUSE_DOWN):
            last = (new.x, new.y)
        if new.type == KEY_DOWN:
            keys.add((new.vk, new.scan))
        elif new.type == KEY_UP:
            keys.discard((new.vk, new.scan))
        if new.type == MOUSE_DOWN:
            held.add(new.button)
        elif new.type == MOUSE_UP:
            held.discard(new.button)
        result.append(new)
    return result


def format_ms(ms: int) -> str:
    if ms < 1000:
        return f"{ms} ms"
    if ms < 60_000:
        return f"{ms / 1000:.2f} s"
    minutes, rest = divmod(ms, 60_000)
    if minutes < 60:
        return f"{minutes} min {rest / 1000:04.1f} s"
    hours, minutes = divmod(minutes, 60)
    return f"{hours} h {minutes:02} min"
