import tempfile
import unittest
from pathlib import Path

from PySide6.QtCore import QAbstractAnimation
from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QWidget

from app_settings import AppSettings, SettingsRepository
from desktop_ui import DesktopWindow, DrawingPanel, GameScreen, format_observations
from game_state import GameState
from persistence import SaveRepository


class DesktopWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.application = QApplication.instance() or QApplication([])
        cls.application.setQuitOnLastWindowClosed(False)

    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        data_directory = Path(self.temporary_directory.name)
        self.save_repository = SaveRepository(data_directory / "save.json")
        self.settings_repository = SettingsRepository(data_directory / "settings.json")
        self.window = DesktopWindow(
            AppSettings(reduced_motion=True),
            self.settings_repository,
            self.save_repository,
        )
        self.addCleanup(self.window.close)
        self.addCleanup(self.window.deleteLater)
        self.window.show()
        self.application.processEvents()

    def test_menu_exposes_requested_actions_and_disables_continue_without_save(self) -> None:
        self.assertTrue(self.window.menu_screen.new_game_button.isVisible())
        self.assertFalse(self.window.menu_screen.continue_button.isEnabled())
        self.assertTrue(self.window.menu_screen.options_button.isVisible())
        self.assertTrue(self.window.menu_screen.exit_button.isVisible())

    def test_new_game_autosaves_and_continue_restores_active_corpse(self) -> None:
        self.window.menu_screen.new_game_button.click()
        game_screen = self.window._find_game_screen()
        self.assertIsInstance(game_screen, GameScreen)

        game_screen.corpse_buttons["zombi"].click()
        self.assertEqual(game_screen.game.player.active_corpse_key, "zombi")
        self.assertTrue(self.save_repository.has_save())

        game_screen.menu_requested.emit()
        self.application.processEvents()
        self.assertTrue(self.window.menu_screen.continue_button.isEnabled())
        self.window.menu_screen.continue_button.click()

        restored_screen = self.window._find_game_screen()
        self.assertIsNotNone(restored_screen)
        self.assertEqual(restored_screen.game.player.active_corpse_key, "zombi")

    def test_saving_options_applies_window_accessibility_preferences(self) -> None:
        self.window.menu_screen.options_button.click()
        options_screen = self.window._find_options_screen()
        self.assertIsNotNone(options_screen)
        options_screen.reduced_motion.setChecked(True)
        options_screen.text_scale.setCurrentIndex(
            options_screen.text_scale.findData(1.1)
        )
        save_button = next(
            button
            for button in options_screen.findChildren(QPushButton)
            if button.text() == "Guardar cambios"
        )
        save_button.click()

        self.assertTrue(self.window.settings.reduced_motion)
        self.assertEqual(self.window.settings.text_scale, 1.1)
        self.assertTrue(self.settings_repository.load().reduced_motion)

    def test_saving_text_scale_updates_existing_screen_role_fonts(self) -> None:
        self.window.menu_screen.new_game_button.click()
        game_screen = self.window._find_game_screen()
        self.assertIsNotNone(game_screen)
        game_title = next(
            label
            for label in game_screen.findChildren(QLabel)
            if label.property("roleFontPointSize") == 16
        )
        wrapped_explanation = next(
            label
            for label in game_screen.findChildren(QLabel)
            if label.text().startswith("Más adelante")
        )

        self.window._open_options(game_screen)
        options_screen = self.window._find_options_screen()
        options_screen.text_scale.setCurrentIndex(
            options_screen.text_scale.findData(1.2)
        )
        save_button = next(
            button
            for button in options_screen.findChildren(QPushButton)
            if button.text() == "Guardar cambios"
        )
        save_button.click()

        self.assertEqual(game_screen.settings.text_scale, 1.2)
        self.assertAlmostEqual(game_title.font().pointSizeF(), 19.2)
        self.assertGreaterEqual(
            wrapped_explanation.height(),
            wrapped_explanation.sizeHint().height(),
        )

    def test_reduced_motion_cancels_active_panel_reveal(self) -> None:
        self.window.settings = AppSettings(reduced_motion=False)
        self.window._show_screen(self.window.menu_screen)
        animation = self.window._animation_group
        self.assertIsNotNone(animation)
        self.assertEqual(animation.state(), QAbstractAnimation.State.Running)

        self.window.settings = AppSettings(reduced_motion=True)
        self.window._reveal_panels(self.window.menu_screen)

        self.assertIsNone(self.window._animation_group)
        self.assertTrue(
            all(
                panel.get_reveal_progress() == 1.0
                for panel in self.window.menu_screen.findChildren(DrawingPanel)
            )
        )

    def test_game_screen_reveal_fits_screen_transition_motion_budget(self) -> None:
        self.window.settings = AppSettings(reduced_motion=False)
        self.window.menu_screen.new_game_button.click()

        self.assertLessEqual(self.window._animation_group.duration(), 400)

    def test_game_screen_shows_initial_perception_immediately(self) -> None:
        self.window.menu_screen.new_game_button.click()
        game_screen = self.window._find_game_screen()

        self.assertEqual(
            game_screen.current_description.text(),
            format_observations(game_screen.game.observe()),
        )

    def test_future_map_explanation_is_not_clipped(self) -> None:
        self.window._open_game(GameState())
        self.application.processEvents()
        explanation = next(
            label
            for label in self.window._find_game_screen().findChildren(QLabel)
            if label.text().startswith("Más adelante")
        )

        self.assertGreaterEqual(
            explanation.height(),
            explanation.sizeHint().height(),
        )

    def test_screen_without_panels_cancels_active_reveal(self) -> None:
        self.window.settings = AppSettings(reduced_motion=False)
        self.window._show_screen(self.window.menu_screen)
        animation = self.window._animation_group
        self.assertIsNotNone(animation)

        self.window._reveal_panels(QWidget())

        self.assertEqual(animation.state(), QAbstractAnimation.State.Stopped)
        self.assertIsNone(self.window._animation_group)


if __name__ == "__main__":
    unittest.main()
