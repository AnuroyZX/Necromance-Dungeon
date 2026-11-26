"""PySide6 desktop interface for Necromancer Dungeon."""

from __future__ import annotations

from PySide6.QtCore import (
    QEasingCurve,
    QPauseAnimation,
    QParallelAnimationGroup,
    QPropertyAnimation,
    QSequentialAnimationGroup,
    Qt,
    Signal,
    Property,
)
from PySide6.QtGui import QColor, QFont, QFontDatabase, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSizePolicy,
    QStackedWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from app_settings import (
    TEXT_SCALES,
    WINDOW_SIZES,
    AppSettings,
    SettingsRepository,
)
from events import ActionOutcome, ActionResult
from game_state import GameState
from persistence import SaveRepository, StorageError


INK = "#111113"
PANEL = "#1c1b1f"
PANEL_RAISED = "#242328"
PAPER = "#f2f0ee"
ASH = "#a19da4"
MUTED = "#6e6a71"
EDGE = "#49464d"
CRIMSON = "#8f2d3a"
BLUE = "#526f9e"
BASE_FONT_POINTS = 11
PANEL_REVEAL_DURATION_MS = 220
PANEL_REVEAL_STAGGER_MS = 45


APP_STYLESHEET = f"""
QWidget {{
    background-color: {INK};
    color: {PAPER};
}}
QLabel {{
    background: transparent;
}}
QPushButton {{
    background-color: {PANEL_RAISED};
    color: {PAPER};
    border: 1px solid {EDGE};
    border-radius: 5px;
    padding: 10px 13px;
    text-align: left;
}}
QPushButton:hover {{
    background-color: #292a31;
    border-color: {BLUE};
}}
QPushButton:focus {{
    border: 1px solid {BLUE};
}}
QPushButton:checked {{
    background-color: #342126;
    border-color: {CRIMSON};
}}
QPushButton:disabled {{
    color: {MUTED};
    background-color: #19181b;
    border-color: #302e33;
}}
QComboBox, QPlainTextEdit {{
    background-color: {PANEL};
    color: {PAPER};
    border: 1px solid {EDGE};
    border-radius: 5px;
    padding: 8px;
    selection-background-color: {CRIMSON};
}}
QComboBox:focus, QPlainTextEdit:focus {{
    border-color: {BLUE};
}}
QComboBox QAbstractItemView {{
    background-color: {PANEL};
    color: {PAPER};
    selection-background-color: {CRIMSON};
    border: 1px solid {EDGE};
}}
QCheckBox {{
    spacing: 10px;
}}
QCheckBox::indicator {{
    width: 16px;
    height: 16px;
    border: 1px solid {EDGE};
    border-radius: 3px;
    background: {PANEL};
}}
QCheckBox::indicator:hover {{
    border-color: {BLUE};
}}
QCheckBox::indicator:checked {{
    background: {CRIMSON};
    border-color: {CRIMSON};
}}
QToolButton {{
    color: {PAPER};
    background: transparent;
    border: none;
    padding: 7px 0;
    text-align: left;
}}
QToolButton:hover {{
    color: {BLUE};
}}
"""


OUTCOME_MESSAGES = {
    ActionOutcome.MOVED: "Avanzas.",
    ActionOutcome.BLOCKED: "No encuentras una salida en esa dirección.",
    ActionOutcome.COLLISION: "Avanzas a tientas y chocas contra una pared.",
    ActionOutcome.BARRIER_BLOCKED: "",
    ActionOutcome.INVALID_DIRECTION: "Dirección no válida.",
    ActionOutcome.ESCAPED: "La puerta cede. Has escapado de la prisión.",
    ActionOutcome.POSSESSED: "",
    ActionOutcome.UNKNOWN_CORPSE: "No conoces ese cadáver.",
    ActionOutcome.TERMINAL: "La partida ya terminó: has escapado de la prisión.",
}


def format_observations(observations: tuple[str, ...]) -> str:
    if not observations:
        return "No percibes nada útil desde este cadáver."
    return "\n".join(observations)


def format_action_result(result: ActionResult) -> str:
    lines: list[str] = []
    if result.outcome is ActionOutcome.POSSESSED and result.subject is not None:
        lines.append(f"Tu conciencia ocupa el cuerpo: {result.subject}.")
    elif OUTCOME_MESSAGES[result.outcome]:
        lines.append(OUTCOME_MESSAGES[result.outcome])

    if result.detail:
        lines.append(result.detail)
    if result.observations:
        lines.append(format_observations(result.observations))
    return "\n".join(lines)


def set_role_font(
    widget: QWidget,
    point_size: float,
    scale: float,
    weight: QFont.Weight | None = None,
) -> None:
    font = widget.font()
    font.setPointSizeF(point_size * scale)
    if weight is not None:
        font.setWeight(weight)
    widget.setFont(font)
    widget.setProperty("roleFontPointSize", point_size)
    widget.setProperty("roleFontWeight", int(weight) if weight is not None else -1)


class DrawingPanel(QFrame):
    """Panel whose outline is traced once when its screen becomes active."""

    def __init__(
        self,
        title: str | None = None,
        *,
        outline_color: str = EDGE,
        text_scale: float = 1.0,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("drawingPanel")
        self._outline_color = QColor(outline_color)
        self._reveal_progress = 1.0
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setStyleSheet(
            f"QFrame#drawingPanel {{ background-color: {PANEL}; border: none; }}"
        )

        self.content_layout = QVBoxLayout(self)
        self.content_layout.setContentsMargins(18, 17, 18, 18)
        self.content_layout.setSpacing(12)
        if title:
            title_label = QLabel(title)
            title_label.setStyleSheet(f"color: {ASH};")
            set_role_font(
                title_label,
                10,
                text_scale,
                QFont.Weight.DemiBold,
            )
            self.content_layout.addWidget(title_label)

    def get_reveal_progress(self) -> float:
        return self._reveal_progress

    def set_reveal_progress(self, progress: float) -> None:
        self._reveal_progress = max(0.0, min(1.0, progress))
        self.update()

    reveal_progress = Property(float, get_reveal_progress, set_reveal_progress)

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        if self._reveal_progress <= 0.0:
            return

        bounds = self.rect().adjusted(1, 1, -1, -1)
        points = (
            (float(bounds.left()), float(bounds.top())),
            (float(bounds.right()), float(bounds.top())),
            (float(bounds.right()), float(bounds.bottom())),
            (float(bounds.left()), float(bounds.bottom())),
            (float(bounds.left()), float(bounds.top())),
        )
        total_length = 2.0 * (bounds.width() + bounds.height())
        remaining_length = total_length * self._reveal_progress
        path = QPainterPath()
        path.moveTo(*points[0])

        for start, end in zip(points, points[1:]):
            delta_x = end[0] - start[0]
            delta_y = end[1] - start[1]
            segment_length = (delta_x**2 + delta_y**2) ** 0.5
            if remaining_length >= segment_length:
                path.lineTo(*end)
                remaining_length -= segment_length
                continue
            if segment_length:
                fraction = remaining_length / segment_length
                path.lineTo(
                    start[0] + delta_x * fraction,
                    start[1] + delta_y * fraction,
                )
            break

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(self._outline_color, 1.2))
        painter.drawPath(path)
        painter.end()


class MainMenuScreen(QWidget):
    new_game_requested = Signal()
    continue_requested = Signal()
    options_requested = Signal()
    exit_requested = Signal()

    def __init__(
        self,
        text_scale: float = 1.0,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(44, 30, 44, 30)
        root.setSpacing(20)

        masthead = QHBoxLayout()
        title = QLabel("Necromancer Dungeon")
        title.setStyleSheet(f"color: {PAPER};")
        set_role_font(title, 15, text_scale, QFont.Weight.DemiBold)
        masthead.addWidget(title)
        masthead.addStretch(1)
        masthead.addWidget(self._quiet_label("Una prisión que solo puedes sentir"))
        root.addLayout(masthead)
        root.addStretch(1)

        columns = QHBoxLayout()
        columns.setSpacing(44)
        introduction = QVBoxLayout()
        introduction.setSpacing(18)
        headline = QLabel("No ves la prisión.\nLa sientes.")
        headline.setWordWrap(True)
        set_role_font(headline, 34, text_scale)
        introduction.addWidget(headline)
        introduction.addWidget(
            self._quiet_label(
                "Tu conciencia habita cuerpos muertos. Cada uno percibe "
                "un fragmento distinto del camino hacia afuera."
            )
        )
        introduction.addStretch(1)

        actions_panel = DrawingPanel("Comenzar", text_scale=text_scale)
        actions_panel.setMinimumWidth(270)
        self.new_game_button = self._button("Nueva partida", primary=True)
        self.continue_button = self._button("Continuar")
        self.options_button = self._button("Opciones")
        self.exit_button = self._button("Salir")
        self.new_game_button.clicked.connect(self.new_game_requested.emit)
        self.continue_button.clicked.connect(self.continue_requested.emit)
        self.options_button.clicked.connect(self.options_requested.emit)
        self.exit_button.clicked.connect(self.exit_requested.emit)
        for button in (
            self.new_game_button,
            self.continue_button,
            self.options_button,
            self.exit_button,
        ):
            actions_panel.content_layout.addWidget(button)

        columns.addLayout(introduction, 3)
        columns.addWidget(actions_panel, 2)
        root.addLayout(columns, 4)
        root.addStretch(1)
        root.addWidget(
            self._quiet_label("La oscuridad no es silencio. Aprende a escucharla.")
        )

    def set_continue_available(self, available: bool) -> None:
        self.continue_button.setEnabled(available)

    @staticmethod
    def _quiet_label(text: str) -> QLabel:
        label = QLabel(text)
        label.setWordWrap(True)
        label.setStyleSheet(f"color: {ASH};")
        return label

    @staticmethod
    def _button(text: str, *, primary: bool = False) -> QPushButton:
        button = QPushButton(text)
        if primary:
            button.setStyleSheet(
                f"QPushButton {{ border-left: 3px solid {CRIMSON}; }}"
            )
        return button


class OptionsScreen(QWidget):
    back_requested = Signal()
    settings_requested = Signal(object)

    def __init__(self, settings: AppSettings, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(44, 30, 44, 30)
        root.setSpacing(20)

        heading = QLabel("Opciones")
        set_role_font(heading, 26, settings.text_scale)
        root.addWidget(heading)
        root.addWidget(self._label("Ajusta la lectura y el espacio de juego."))

        panel = DrawingPanel("Interfaz", text_scale=settings.text_scale)
        panel.setMaximumWidth(640)
        form = QGridLayout()
        form.setHorizontalSpacing(28)
        form.setVerticalSpacing(18)

        form.addWidget(self._label("Tamaño de ventana"), 0, 0)
        self.window_size = QComboBox()
        for width, height in WINDOW_SIZES:
            self.window_size.addItem(
                f"{width} × {height}",
                f"{width}x{height}",
            )
        self.window_size.setCurrentIndex(
            self.window_size.findData(
                f"{settings.window_width}x{settings.window_height}"
            )
        )
        form.addWidget(self.window_size, 0, 1)

        form.addWidget(self._label("Tamaño del texto"), 1, 0)
        self.text_scale = QComboBox()
        for scale in TEXT_SCALES:
            label = {
                0.9: "Pequeño",
                1.0: "Normal",
                1.1: "Grande",
                1.2: "Muy grande",
            }[scale]
            self.text_scale.addItem(label, scale)
        self.text_scale.setCurrentIndex(self.text_scale.findData(settings.text_scale))
        form.addWidget(self.text_scale, 1, 1)

        self.reduced_motion = QCheckBox("Reducir movimiento")
        self.reduced_motion.setChecked(settings.reduced_motion)
        form.addWidget(self.reduced_motion, 2, 0, 1, 2)
        form.addWidget(
            self._label("Desactiva el trazo de los paneles al cambiar de pantalla."),
            3,
            0,
            1,
            2,
        )
        panel.content_layout.addLayout(form)
        root.addWidget(panel, alignment=Qt.AlignmentFlag.AlignLeft)
        root.addStretch(1)

        actions = QHBoxLayout()
        actions.addStretch(1)
        back_button = QPushButton("Volver")
        save_button = QPushButton("Guardar cambios")
        save_button.setStyleSheet(
            f"QPushButton {{ border-left: 3px solid {CRIMSON}; }}"
        )
        back_button.clicked.connect(self.back_requested.emit)
        save_button.clicked.connect(self._submit_settings)
        actions.addWidget(back_button)
        actions.addWidget(save_button)
        root.addLayout(actions)

    def _submit_settings(self) -> None:
        width, height = (
            int(part) for part in self.window_size.currentData().split("x")
        )
        self.settings_requested.emit(
            AppSettings(
                window_width=width,
                window_height=height,
                text_scale=self.text_scale.currentData(),
                reduced_motion=self.reduced_motion.isChecked(),
            )
        )

    @staticmethod
    def _label(text: str) -> QLabel:
        label = QLabel(text)
        label.setStyleSheet(f"color: {ASH};")
        return label


class GameScreen(QWidget):
    menu_requested = Signal()
    options_requested = Signal()
    save_error = Signal(str)

    def __init__(
        self,
        game: GameState,
        save_repository: SaveRepository,
        settings: AppSettings,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.game = game
        self.save_repository = save_repository
        self.settings = settings
        self.history: list[str] = []
        self.corpse_buttons: dict[str, QPushButton] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 20)
        root.setSpacing(12)

        masthead = QHBoxLayout()
        title = QLabel("Necromancer Dungeon")
        set_role_font(title, 16, settings.text_scale, QFont.Weight.DemiBold)
        masthead.addWidget(title)
        masthead.addStretch(1)
        self.corpse_status = QLabel()
        self.corpse_status.setStyleSheet(f"color: {ASH};")
        masthead.addWidget(self.corpse_status)
        root.addLayout(masthead)

        columns = QHBoxLayout()
        columns.setSpacing(12)
        controls = self._build_controls()
        workspace = self._build_workspace()
        perception = self._build_perception()
        columns.addWidget(controls, 0)
        columns.addWidget(workspace, 1)
        columns.addWidget(perception, 0)
        root.addLayout(columns, 1)

        initial_observation = format_observations(self.game.observe())
        self.current_description.setText(initial_observation)
        self._append_history(initial_observation)
        self._refresh_status()
        self._refresh_controls()

    def _build_controls(self) -> DrawingPanel:
        panel = DrawingPanel(
            "Acciones",
            outline_color=CRIMSON,
            text_scale=self.settings.text_scale,
        )
        panel.setMinimumWidth(210)
        panel.setMaximumWidth(250)

        movement = QGridLayout()
        movement.setSpacing(5)
        movement.addWidget(self._action_button("Norte", lambda: self._move("norte")), 0, 1)
        movement.addWidget(self._action_button("Oeste", lambda: self._move("oeste")), 1, 0)
        movement.addWidget(self._action_button("Este", lambda: self._move("este")), 1, 2)
        movement.addWidget(self._action_button("Sur", lambda: self._move("sur")), 2, 1)
        for column in range(3):
            movement.setColumnStretch(column, 1)
        panel.content_layout.addLayout(movement)

        observe_button = self._action_button("Observar", self._observe)
        panel.content_layout.addWidget(observe_button)
        panel.content_layout.addWidget(self._section_label("Cuerpos"))

        for corpse_key, corpse in self.game.player.known_corpses.items():
            button = self._action_button(
                corpse.name,
                lambda _checked=False, key=corpse_key: self._possess(key),
            )
            button.setCheckable(True)
            self.corpse_buttons[corpse_key] = button
            panel.content_layout.addWidget(button)

        panel.content_layout.addStretch(1)
        options_button = self._action_button("Opciones", self.options_requested.emit)
        menu_button = self._action_button("Volver al menú", self.menu_requested.emit)
        panel.content_layout.addWidget(options_button)
        panel.content_layout.addWidget(menu_button)
        return panel

    def _build_workspace(self) -> DrawingPanel:
        panel = DrawingPanel(
            "Memoria del calabozo",
            text_scale=self.settings.text_scale,
        )
        panel.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        panel.content_layout.addStretch(1)

        placeholder = QLabel("El recuerdo todavía está vacío.")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        placeholder.setStyleSheet("color: #77737b;")
        set_role_font(placeholder, 19, self.settings.text_scale)
        panel.content_layout.addWidget(placeholder)

        explanation = QLabel(
            "Más adelante podrás dibujar la prisión a mano y gastar energía "
            "para conservar lo que descubres."
        )
        explanation.setWordWrap(True)
        explanation.setAlignment(Qt.AlignmentFlag.AlignCenter)
        explanation.setStyleSheet(f"color: {MUTED};")
        explanation.setMaximumWidth(420)
        set_role_font(explanation, BASE_FONT_POINTS, self.settings.text_scale)
        explanation.setProperty("scaleWrappedHeight", True)
        explanation.setMinimumHeight(explanation.sizeHint().height())
        panel.content_layout.addWidget(explanation, alignment=Qt.AlignmentFlag.AlignCenter)
        panel.content_layout.addStretch(1)
        return panel

    def _build_perception(self) -> DrawingPanel:
        panel = DrawingPanel(
            "Percepción",
            text_scale=self.settings.text_scale,
        )
        panel.setMinimumWidth(260)
        panel.setMaximumWidth(340)
        panel.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)

        self.current_description = QLabel()
        self.current_description.setWordWrap(True)
        self.current_description.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom
        )
        self.current_description.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        panel.content_layout.addStretch(1)
        panel.content_layout.addWidget(self.current_description)

        self.history_toggle = QToolButton()
        self.history_toggle.setText("Mostrar historial")
        self.history_toggle.setCheckable(True)
        self.history_toggle.toggled.connect(self._toggle_history)
        panel.content_layout.addWidget(self.history_toggle)

        self.history_view = QPlainTextEdit()
        self.history_view.setReadOnly(True)
        self.history_view.setMinimumHeight(170)
        self.history_view.setVisible(False)
        panel.content_layout.addWidget(self.history_view)
        return panel

    def _move(self, direction: str) -> None:
        self._handle_result(self.game.move(direction))

    def _observe(self) -> None:
        observations = format_observations(self.game.observe())
        self.current_description.setText(observations)
        self._append_history(observations)

    def _possess(self, corpse_key: str) -> None:
        corpse = self.game.player.known_corpses[corpse_key]
        self._handle_result(self.game.possess(corpse.name))

    def _handle_result(self, result: ActionResult) -> None:
        message = format_action_result(result)
        if message:
            self._append_history(message)
        if result.observations:
            self.current_description.setText(
                format_observations(result.observations)
            )
        elif result.outcome in {
            ActionOutcome.COLLISION,
            ActionOutcome.BLOCKED,
            ActionOutcome.BARRIER_BLOCKED,
            ActionOutcome.INVALID_DIRECTION,
            ActionOutcome.TERMINAL,
        }:
            self.current_description.setText(message)

        if result.outcome in {
            ActionOutcome.MOVED,
            ActionOutcome.ESCAPED,
            ActionOutcome.POSSESSED,
        }:
            try:
                self.save_repository.save(self.game)
            except StorageError as error:
                self.save_error.emit(str(error))

        self._refresh_status()
        self._refresh_controls()

    def _append_history(self, message: str) -> None:
        self.history.append(message)
        self.history_view.setPlainText("\n\n".join(self.history))
        scrollbar = self.history_view.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
        self.history_toggle.setText(f"Historial ({len(self.history)})")

    def _toggle_history(self, expanded: bool) -> None:
        self.history_view.setVisible(expanded)
        self.history_toggle.setText(
            f"Ocultar historial ({len(self.history)})"
            if expanded
            else f"Historial ({len(self.history)})"
        )

    def _refresh_status(self) -> None:
        corpse = self.game.player.active_corpse
        self.corpse_status.setText(f"Controlando: {corpse.name}")
        for corpse_key, button in self.corpse_buttons.items():
            button.setChecked(corpse_key == self.game.player.active_corpse_key)

    def _refresh_controls(self) -> None:
        available = not self.game.won
        for button in self.findChildren(QPushButton):
            button.setEnabled(available)
        if self.game.won:
            for button in self.findChildren(QPushButton):
                if button.text() in {"Opciones", "Volver al menú"}:
                    button.setEnabled(True)

    @staticmethod
    def _section_label(text: str) -> QLabel:
        label = QLabel(text)
        label.setStyleSheet(f"color: {ASH}; padding-top: 6px;")
        return label

    @staticmethod
    def _action_button(text: str, callback) -> QPushButton:
        button = QPushButton(text)
        button.clicked.connect(callback)
        return button


class DesktopWindow(QMainWindow):
    def __init__(
        self,
        settings: AppSettings,
        settings_repository: SettingsRepository,
        save_repository: SaveRepository,
    ) -> None:
        super().__init__()
        self.settings = settings
        self.settings_repository = settings_repository
        self.save_repository = save_repository
        self._options_return_widget: QWidget | None = None
        self._animation_group: QSequentialAnimationGroup | None = None
        self.setWindowTitle("Necromancer Dungeon")
        self.setMinimumSize(960, 640)
        self.resize(settings.window_width, settings.window_height)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self.menu_screen = MainMenuScreen(settings.text_scale)
        self.stack.addWidget(self.menu_screen)
        self.menu_screen.new_game_requested.connect(self._start_new_game)
        self.menu_screen.continue_requested.connect(self._continue_game)
        self.menu_screen.options_requested.connect(
            lambda: self._open_options(self.menu_screen)
        )
        self.menu_screen.exit_requested.connect(self.close)
        self._refresh_continue_button()
        self._show_screen(self.menu_screen)

    def _start_new_game(self) -> None:
        if self.save_repository.has_save():
            answer = QMessageBox.question(
                self,
                "Iniciar una nueva partida",
                "La nueva partida reemplazará el guardado actual. ¿Quieres continuar?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if answer is not QMessageBox.StandardButton.Yes:
                return

        game = GameState()
        try:
            self.save_repository.save(game)
        except StorageError as error:
            self._show_storage_error(error)
            return
        self._open_game(game)

    def _continue_game(self) -> None:
        try:
            game = self.save_repository.load()
        except StorageError as error:
            self._show_storage_error(error)
            return

        if game is None:
            self._refresh_continue_button()
            return
        self._open_game(game)

    def _open_game(self, game: GameState) -> None:
        old_screen = self._find_game_screen()
        if old_screen is not None:
            self.stack.removeWidget(old_screen)
            old_screen.deleteLater()

        screen = GameScreen(game, self.save_repository, self.settings)
        screen.menu_requested.connect(lambda: self._show_screen(self.menu_screen))
        screen.options_requested.connect(lambda: self._open_options(screen))
        screen.save_error.connect(self._show_storage_error)
        self.stack.addWidget(screen)
        self._show_screen(screen)
        self._refresh_continue_button()

    def _open_options(self, return_widget: QWidget) -> None:
        self._options_return_widget = return_widget
        current_options = self._find_options_screen()
        if current_options is not None:
            self.stack.removeWidget(current_options)
            current_options.deleteLater()

        screen = OptionsScreen(self.settings)
        screen.back_requested.connect(self._return_from_options)
        screen.settings_requested.connect(self._apply_settings)
        self.stack.addWidget(screen)
        self._show_screen(screen)

    def _apply_settings(self, settings: AppSettings) -> None:
        try:
            self.settings_repository.save(settings)
        except StorageError as error:
            self._show_storage_error(error)
            return

        self.settings = settings
        self.resize(settings.window_width, settings.window_height)
        self._apply_text_scale(settings.text_scale)
        game_screen = self._find_game_screen()
        if game_screen is not None:
            game_screen.settings = settings
        self._return_from_options()

    def _return_from_options(self) -> None:
        return_widget = self._options_return_widget or self.menu_screen
        self._options_return_widget = None
        self._show_screen(return_widget)

    def _show_screen(self, screen: QWidget) -> None:
        self.stack.setCurrentWidget(screen)
        self._reveal_panels(screen)

    def _reveal_panels(self, screen: QWidget) -> None:
        panels = screen.findChildren(DrawingPanel)
        if self._animation_group is not None:
            self._animation_group.stop()
            self._animation_group.deleteLater()
            self._animation_group = None

        if self.settings.reduced_motion or not panels:
            for panel in panels:
                panel.set_reveal_progress(1.0)
            return

        animation_group = QParallelAnimationGroup(self)
        for index, panel in enumerate(panels):
            panel.set_reveal_progress(0.0)
            panel_sequence = QSequentialAnimationGroup(animation_group)
            if index:
                panel_sequence.addAnimation(
                    QPauseAnimation(index * PANEL_REVEAL_STAGGER_MS)
                )
            animation = QPropertyAnimation(
                panel,
                b"reveal_progress",
                panel_sequence,
            )
            animation.setDuration(PANEL_REVEAL_DURATION_MS)
            animation.setStartValue(0.0)
            animation.setEndValue(1.0)
            animation.setEasingCurve(QEasingCurve.Type.OutCubic)
            panel_sequence.addAnimation(animation)
            animation_group.addAnimation(panel_sequence)

        self._animation_group = animation_group
        animation_group.start()

    def _apply_text_scale(self, scale: float) -> None:
        base_font = QFontDatabase.systemFont(
            QFontDatabase.SystemFont.GeneralFont
        )
        base_font.setPointSizeF(BASE_FONT_POINTS * scale)
        QApplication.setFont(base_font)
        for widget in self.findChildren(QWidget):
            point_size = widget.property("roleFontPointSize")
            if point_size is None:
                continue
            weight_value = widget.property("roleFontWeight")
            weight = (
                QFont.Weight(weight_value)
                if isinstance(weight_value, int) and weight_value >= 0
                else None
            )
            set_role_font(widget, float(point_size), scale, weight)
            if widget.property("scaleWrappedHeight"):
                widget.setMinimumHeight(widget.sizeHint().height())

    def _refresh_continue_button(self) -> None:
        self.menu_screen.set_continue_available(self.save_repository.has_save())

    def _find_game_screen(self) -> GameScreen | None:
        for index in range(self.stack.count()):
            widget = self.stack.widget(index)
            if isinstance(widget, GameScreen):
                return widget
        return None

    def _find_options_screen(self) -> OptionsScreen | None:
        for index in range(self.stack.count()):
            widget = self.stack.widget(index)
            if isinstance(widget, OptionsScreen):
                return widget
        return None

    def _show_storage_error(self, message: str | Exception) -> None:
        QMessageBox.critical(self, "No se pudieron guardar los datos", str(message))


def run_desktop_game() -> int:
    application = QApplication.instance() or QApplication([])
    application.setApplicationName("Necromancer Dungeon")
    application.setStyle("Fusion")
    application.setStyleSheet(APP_STYLESHEET)
    application.setFont(QFontDatabase.systemFont(QFontDatabase.SystemFont.GeneralFont))

    settings_repository = SettingsRepository()
    save_repository = SaveRepository()
    try:
        settings = settings_repository.load()
    except (StorageError, ValueError) as error:
        QMessageBox.warning(
            None,
            "Opciones restablecidas",
            f"No se pudieron leer las opciones guardadas. Se usarán los valores "
            f"predeterminados.\n\n{error}",
        )
        settings = AppSettings()

    base_font = application.font()
    base_font.setPointSizeF(BASE_FONT_POINTS * settings.text_scale)
    application.setFont(base_font)
    window = DesktopWindow(settings, settings_repository, save_repository)
    window.show()
    return application.exec()


def default_save_path() -> Path:
    """Expose the save path for support information and diagnostics."""
    return SaveRepository().store.path
