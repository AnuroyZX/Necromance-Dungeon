"""Persisted preferences for the desktop presentation."""

from dataclasses import asdict, dataclass
from pathlib import Path

from persistence import JsonFileStore, StorageError, default_data_directory


WINDOW_SIZES = ((1024, 680), (1280, 800), (1440, 900))
TEXT_SCALES = (0.9, 1.0, 1.1, 1.2)
DEFAULT_WINDOW_SIZE = WINDOW_SIZES[1]
DEFAULT_TEXT_SCALE = TEXT_SCALES[1]


@dataclass(frozen=True)
class AppSettings:
    window_width: int = DEFAULT_WINDOW_SIZE[0]
    window_height: int = DEFAULT_WINDOW_SIZE[1]
    text_scale: float = DEFAULT_TEXT_SCALE
    reduced_motion: bool = False

    def __post_init__(self) -> None:
        if type(self.window_width) is not int or type(self.window_height) is not int:
            raise ValueError("Las dimensiones de ventana deben ser enteros.")
        if (self.window_width, self.window_height) not in WINDOW_SIZES:
            raise ValueError("El tamaño de ventana no está entre las opciones permitidas.")
        if isinstance(self.text_scale, bool) or not isinstance(
            self.text_scale, (int, float)
        ):
            raise ValueError("El tamaño de texto debe ser un valor numérico.")
        if self.text_scale not in TEXT_SCALES:
            raise ValueError("El tamaño de texto no está entre las opciones permitidas.")
        if not isinstance(self.reduced_motion, bool):
            raise ValueError("reduced_motion debe ser booleano.")


class SettingsRepository:
    def __init__(self, path: Path | None = None) -> None:
        settings_path = path or default_data_directory() / "settings.json"
        self.store = JsonFileStore(settings_path)

    def load(self) -> AppSettings:
        data = self.store.read()
        if data is None:
            return AppSettings()

        try:
            settings_data = data["settings"]
            if not isinstance(settings_data, dict):
                raise ValueError("settings debe ser un objeto JSON.")
            return AppSettings(
                window_width=settings_data["window_width"],
                window_height=settings_data["window_height"],
                text_scale=settings_data["text_scale"],
                reduced_motion=settings_data["reduced_motion"],
            )
        except (KeyError, TypeError, ValueError) as error:
            raise StorageError(f"El archivo de opciones no es válido: {error}") from error

    def save(self, settings: AppSettings) -> None:
        self.store.write({"settings": asdict(settings)})
