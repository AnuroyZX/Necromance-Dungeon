"""Atomic JSON storage for local save games and application settings."""

from __future__ import annotations

import json
import os
from pathlib import Path
import tempfile
from typing import Any

from game_state import GameState


SAVE_FORMAT_VERSION = 1
APPLICATION_DIRECTORY = "NecromancerDungeon"


class StorageError(Exception):
    """Raised when persisted game or settings data cannot be read or written."""


def default_data_directory() -> Path:
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        return Path(local_app_data) / APPLICATION_DIRECTORY
    return Path.home() / ".local" / "share" / APPLICATION_DIRECTORY


class JsonFileStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def read(self) -> dict[str, Any] | None:
        if not self.path.exists():
            return None

        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            raise StorageError(f"JSON no válido en {self.path}: {error}") from error
        except OSError as error:
            raise StorageError(f"No se pudo leer {self.path}: {error}") from error

        if not isinstance(data, dict):
            raise StorageError(f"El contenido de {self.path} debe ser un objeto JSON.")
        return data

    def write(self, data: dict[str, Any]) -> None:
        temporary_path: Path | None = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.path.parent,
                prefix=f".{self.path.name}.",
                suffix=".tmp",
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)
                json.dump(data, temporary_file, ensure_ascii=False, indent=2)
                temporary_file.flush()
                os.fsync(temporary_file.fileno())
            temporary_path.replace(self.path)
        except (OSError, TypeError, ValueError) as error:
            if temporary_path is not None:
                try:
                    temporary_path.unlink(missing_ok=True)
                except OSError:
                    pass
            raise StorageError(f"No se pudo guardar {self.path}: {error}") from error


class SaveRepository:
    def __init__(self, path: Path | None = None) -> None:
        save_path = path or default_data_directory() / "save.json"
        self.store = JsonFileStore(save_path)

    def has_save(self) -> bool:
        return self.store.path.is_file()

    def save(self, game: GameState) -> None:
        self.store.write(
            {
                "version": SAVE_FORMAT_VERSION,
                "game": game.to_snapshot(),
            }
        )

    def load(self) -> GameState | None:
        data = self.store.read()
        if data is None:
            return None
        if data.get("version") != SAVE_FORMAT_VERSION:
            raise StorageError(
                f"Versión de guardado no compatible: {data.get('version')!r}."
            )
        game_data = data.get("game")
        if not isinstance(game_data, dict):
            raise StorageError("El guardado no contiene un estado de juego válido.")

        try:
            return GameState.from_snapshot(game_data)
        except (KeyError, TypeError, ValueError) as error:
            raise StorageError(f"El estado guardado no es válido: {error}") from error
