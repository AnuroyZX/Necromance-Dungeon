"""Resultados estructurados de acciones y percepciones del mundo."""

from dataclasses import dataclass
from enum import Enum

from corpse import Corpse
from prision import Room


class ActionOutcome(Enum):
    MOVED = "moved"
    BLOCKED = "blocked"
    COLLISION = "collision"
    BARRIER_BLOCKED = "barrier_blocked"
    INVALID_DIRECTION = "invalid_direction"
    ESCAPED = "escaped"
    POSSESSED = "possessed"
    UNKNOWN_CORPSE = "unknown_corpse"
    TERMINAL = "terminal"


@dataclass(frozen=True)
class ActionResult:
    outcome: ActionOutcome
    observations: tuple[str, ...] = ()
    detail: str | None = None
    subject: str | None = None


def perceive_room(room: Room, corpse: Corpse) -> tuple[str, ...]:
    observations: list[str] = []
    sensory_messages = (
        ("vision", room.visual),
        ("calor", room.heat),
        ("humedad", room.humidity),
        ("olfato", room.smell),
        ("impacto", room.impact),
    )

    for sense, message in sensory_messages:
        if sense in corpse.senses and message:
            observations.append(message)

    return tuple(observations)
