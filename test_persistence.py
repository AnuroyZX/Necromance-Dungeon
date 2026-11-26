import json
import tempfile
import unittest
from pathlib import Path

from app_settings import AppSettings, SettingsRepository
from game_state import GameState
from persistence import SaveRepository, StorageError


class SaveRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.save_path = Path(self.temporary_directory.name) / "save.json"
        self.repository = SaveRepository(self.save_path)

    def test_round_trip_preserves_room_corpse_and_terminal_state(self) -> None:
        game = GameState()
        game.move("norte")
        game.possess("zombi")

        self.repository.save(game)
        restored = self.repository.load()

        self.assertIsNotNone(restored)
        self.assertEqual(restored.current_room_key, "pasillo")
        self.assertEqual(restored.player.active_corpse_key, "zombi")
        self.assertFalse(restored.won)

    def test_missing_save_returns_no_game(self) -> None:
        self.assertIsNone(self.repository.load())
        self.assertFalse(self.repository.has_save())

    def test_corrupt_json_is_reported(self) -> None:
        self.save_path.write_text("{", encoding="utf-8")

        with self.assertRaises(StorageError):
            self.repository.load()

    def test_unknown_room_is_reported_instead_of_loaded(self) -> None:
        self.save_path.write_text(
            json.dumps(
                {
                    "version": 1,
                    "game": {
                        "current_room_key": "unknown",
                        "active_corpse_key": "esqueleto",
                        "status": "playing",
                    },
                }
            ),
            encoding="utf-8",
        )

        with self.assertRaises(StorageError):
            self.repository.load()


class SettingsRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.settings_path = Path(self.temporary_directory.name) / "settings.json"
        self.repository = SettingsRepository(self.settings_path)

    def test_missing_settings_use_documented_defaults(self) -> None:
        settings = self.repository.load()

        self.assertEqual(settings, AppSettings())

    def test_settings_round_trip(self) -> None:
        settings = AppSettings(
            window_width=1280,
            window_height=800,
            text_scale=1.1,
            reduced_motion=True,
        )

        self.repository.save(settings)

        self.assertEqual(self.repository.load(), settings)

    def test_invalid_window_dimensions_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            AppSettings(
                window_width=100,
                window_height=100,
                text_scale=1.0,
                reduced_motion=False,
            )

    def test_corrupt_settings_are_reported(self) -> None:
        self.settings_path.write_text("not json", encoding="utf-8")

        with self.assertRaises(StorageError):
            self.repository.load()

    def test_invalid_settings_shape_is_reported_as_storage_error(self) -> None:
        self.settings_path.write_text(
            json.dumps({"settings": None}),
            encoding="utf-8",
        )

        with self.assertRaises(StorageError):
            self.repository.load()


if __name__ == "__main__":
    unittest.main()
