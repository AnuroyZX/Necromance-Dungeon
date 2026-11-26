"""Tipos de cadáver y capacidades que determinan su percepción."""

from dataclasses import dataclass
import unicodedata


# Relative attribute tiers; these are design ratings, not physical measurements.
MIN_ATTRIBUTE_RATING = 1
MEDIUM_ATTRIBUTE_RATING = 2
MAX_ATTRIBUTE_RATING = 3


@dataclass(frozen=True)
class Corpse:
    """Cadáver con atributos relativos en una escala de tres niveles."""

    key: str
    name: str
    strength: int
    agility: int
    senses: tuple[str, ...]
    description: str

    def __post_init__(self) -> None:
        for attribute_name, rating in (
            ("strength", self.strength),
            ("agility", self.agility),
        ):
            if not MIN_ATTRIBUTE_RATING <= rating <= MAX_ATTRIBUTE_RATING:
                raise ValueError(
                    f"{attribute_name} debe estar entre "
                    f"{MIN_ATTRIBUTE_RATING} y {MAX_ATTRIBUTE_RATING}."
                )


CORPSES = {
    "esqueleto": Corpse(
        key="esqueleto",
        name="Esqueleto",
        strength=MIN_ATTRIBUTE_RATING,
        agility=MAX_ATTRIBUTE_RATING,
        senses=("impacto",),
        description="Frágil, pero ágil. Percibe el mundo mediante golpes y vibraciones.",
    ),
    "zombi": Corpse(
        key="zombi",
        name="Zombi",
        strength=MAX_ATTRIBUTE_RATING,
        agility=MIN_ATTRIBUTE_RATING,
        senses=("vision", "calor"),
        description="Torpe y rígido, aunque fuerte. Ve de forma borrosa y siente el calor.",
    ),
    "cadaver fresco": Corpse(
        key="cadaver fresco",
        name="Cadáver fresco",
        strength=MEDIUM_ATTRIBUTE_RATING,
        agility=MEDIUM_ATTRIBUTE_RATING,
        senses=("vision", "humedad", "olfato"),
        description="Tiene sentidos más completos: ve mejor y percibe humedad y olores.",
    ),
}


def find_corpse(name: str) -> Corpse | None:
    """Busca un cadáver por su clave o nombre visible."""
    normalized = _normalize_name(name)
    if normalized in CORPSES:
        return CORPSES[normalized]

    return next(
        (
            corpse
            for corpse in CORPSES.values()
            if _normalize_name(corpse.name) == normalized
        ),
        None,
    )


def _normalize_name(name: str) -> str:
    normalized = unicodedata.normalize("NFKD", name.lower())
    without_accents = "".join(
        character for character in normalized if not unicodedata.combining(character)
    )
    return " ".join(without_accents.split())
