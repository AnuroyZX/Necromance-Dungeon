"""Reglas y estado de una partida."""

from __future__ import annotations

from enum import Enum

from corpse import find_corpse
from events import ActionOutcome, ActionResult, perceive_room
from player import Player
from prision import Prison, Room


DIRECTION_ALIASES = {
    "n": "norte",
    "s": "sur",
    "e": "este",
    "o": "oeste",
    "w": "oeste",
    "arriba": "norte",
    "abajo": "sur",
    "derecha": "este",
    "izquierda": "oeste",
}
CARDINAL_DIRECTIONS = frozenset({"norte", "sur", "este", "oeste"})


def normalize_direction(direction: str) -> str | None:
    """Convierte una dirección aceptada a su forma cardinal canónica."""
    normalized = " ".join(direction.lower().split())
    normalized = DIRECTION_ALIASES.get(normalized, normalized)
    if normalized in CARDINAL_DIRECTIONS:
        return normalized
    return None


class GameStatus(Enum):
    PLAYING = "playing"
    ESCAPED = "escaped"


class GameState:
    def __init__(self) -> None:
        self.player = Player()
        self.prison = Prison()
        self.current_room_key = self.prison.start_room
        self.status = GameStatus.PLAYING

    @property
    def current_room(self) -> Room:
        return self.prison.rooms[self.current_room_key]

    @property
    def won(self) -> bool:
        return self.status is GameStatus.ESCAPED

    def to_snapshot(self) -> dict[str, str]:
        return {
            "current_room_key": self.current_room_key,
            "active_corpse_key": self.player.active_corpse_key,
            "status": self.status.value,
        }

    @classmethod
    def from_snapshot(cls, snapshot: dict[str, object]) -> GameState:
        room_key = snapshot["current_room_key"]
        corpse_key = snapshot["active_corpse_key"]
        status_value = snapshot["status"]
        if not isinstance(room_key, str):
            raise ValueError("current_room_key debe ser texto.")
        if not isinstance(corpse_key, str):
            raise ValueError("active_corpse_key debe ser texto.")
        if not isinstance(status_value, str):
            raise ValueError("status debe ser texto.")

        game = cls()
        if room_key not in game.prison.rooms:
            raise ValueError(f"Sala desconocida: {room_key}.")
        if corpse_key not in game.player.known_corpses:
            raise ValueError(f"Cadáver desconocido: {corpse_key}.")

        try:
            game.status = GameStatus(status_value)
        except ValueError as error:
            raise ValueError(f"Estado de partida desconocido: {status_value}.") from error

        if game.status is GameStatus.ESCAPED and not game.prison.rooms[room_key].is_exit:
            raise ValueError("Una partida escapada debe estar en la salida.")
        if game.status is GameStatus.PLAYING and game.prison.rooms[room_key].is_exit:
            raise ValueError("La salida requiere el estado de partida escapada.")

        game.current_room_key = room_key
        game.player.active_corpse_key = corpse_key
        return game

    def observe(self) -> tuple[str, ...]:
        return perceive_room(self.current_room, self.player.active_corpse)

    def move(self, direction: str) -> ActionResult:
        if self.status is GameStatus.ESCAPED:
            return ActionResult(ActionOutcome.TERMINAL)

        normalized = normalize_direction(direction)
        if normalized is None:
            return ActionResult(ActionOutcome.INVALID_DIRECTION)

        destination_key = self.current_room.exits.get(normalized)
        if destination_key is None:
            outcome = (
                ActionOutcome.COLLISION
                if "impacto" in self.player.active_corpse.senses
                else ActionOutcome.BLOCKED
            )
            return ActionResult(outcome)

        barrier = self.current_room.barriers.get(normalized)
        if barrier is not None:
            abilities = {
                "strength": self.player.active_corpse.strength,
                "agility": self.player.active_corpse.agility,
            }
            ability = abilities[barrier.attribute]
            if ability < barrier.minimum:
                return ActionResult(
                    ActionOutcome.BARRIER_BLOCKED,
                    detail=barrier.description,
                )

        self.current_room_key = destination_key
        if self.current_room.is_exit:
            self.status = GameStatus.ESCAPED
            return ActionResult(
                ActionOutcome.ESCAPED,
                observations=self.observe(),
            )

        return ActionResult(
            ActionOutcome.MOVED,
            observations=self.observe(),
        )

    def possess(self, name: str) -> ActionResult:
        if self.status is GameStatus.ESCAPED:
            return ActionResult(ActionOutcome.TERMINAL)

        corpse = find_corpse(name)
        if corpse is None or not self.player.possess(corpse.key):
            return ActionResult(ActionOutcome.UNKNOWN_CORPSE)
        return ActionResult(
            ActionOutcome.POSSESSED,
            observations=self.observe(),
            detail=corpse.description,
            subject=corpse.name,
        )
