"""Mapa fijo de la prisión para el prototipo inicial."""

from dataclasses import dataclass, field
from typing import Literal

from corpse import MAX_ATTRIBUTE_RATING, MEDIUM_ATTRIBUTE_RATING, MIN_ATTRIBUTE_RATING


# The heavy door is for the high-strength corpse; the exit accepts a mid-tier body.
HEAVY_DOOR_STRENGTH_REQUIRED = MAX_ATTRIBUTE_RATING
NARROW_PASSAGE_AGILITY_REQUIRED = MAX_ATTRIBUTE_RATING
EXTERIOR_DOOR_STRENGTH_REQUIRED = MEDIUM_ATTRIBUTE_RATING


@dataclass(frozen=True)
class Barrier:
    attribute: Literal["strength", "agility"]
    minimum: int
    description: str

    def __post_init__(self) -> None:
        if self.attribute not in {"strength", "agility"}:
            raise ValueError("attribute debe ser strength o agility.")
        if not MIN_ATTRIBUTE_RATING <= self.minimum <= MAX_ATTRIBUTE_RATING:
            raise ValueError(
                f"minimum debe estar entre {MIN_ATTRIBUTE_RATING} "
                f"y {MAX_ATTRIBUTE_RATING}."
            )


@dataclass
class Room:
    key: str
    name: str
    exits: dict[str, str] = field(default_factory=dict)
    barriers: dict[str, Barrier] = field(default_factory=dict)
    visual: str = ""
    heat: str = ""
    humidity: str = ""
    smell: str = ""
    impact: str = ""
    is_exit: bool = False


class Prison:
    def __init__(self) -> None:
        self.rooms = self._create_rooms()
        self.start_room = "celda"

    @staticmethod
    def _create_rooms() -> dict[str, Room]:
        rooms = {
            "celda": Room(
                key="celda",
                name="Celda",
                exits={"norte": "pasillo"},
                visual="Una puerta de barrotes conduce al norte. Un catre ocupa la esquina.",
                heat="El aire está frío y quieto.",
                humidity="La piedra está seca.",
                smell="Hueles polvo y hierro oxidado.",
                impact="Tus pasos resuenan entre cuatro paredes. Al norte, los barrotes vibran.",
            ),
            "pasillo": Room(
                key="pasillo",
                name="Pasillo",
                exits={
                    "sur": "celda",
                    "este": "almacen",
                    "norte": "sala_humeda",
                },
                visual="Un pasillo estrecho se abre al este y al norte.",
                heat="Una corriente tibia viene del este.",
                humidity="El suelo se humedece hacia el norte.",
                smell="El olor a moho se intensifica hacia el norte.",
                impact="El eco cambia al este y al norte; no hay pared en esas direcciones.",
            ),
            "almacen": Room(
                key="almacen",
                name="Almacén",
                exits={"oeste": "pasillo", "este": "patio"},
                barriers={
                    "este": Barrier(
                        attribute="strength",
                        minimum=HEAVY_DOOR_STRENGTH_REQUIRED,
                        description="Una puerta pesada bloquea el paso al este.",
                    )
                },
                visual="Cajas apiladas rodean una puerta de hierro hacia el este.",
                heat="Una fuente de calor tenue se encuentra detrás de la puerta oriental.",
                humidity="El aire está seco; el polvo cubre las cajas.",
                smell="Hueles madera vieja y aceite.",
                impact="Tus nudillos golpean cajas huecas. Una puerta sólida está al este.",
            ),
            "sala_humeda": Room(
                key="sala_humeda",
                name="Sala húmeda",
                exits={"sur": "pasillo", "este": "galeria"},
                barriers={
                    "este": Barrier(
                        attribute="agility",
                        minimum=NARROW_PASSAGE_AGILITY_REQUIRED,
                        description="Una abertura estrecha da al este; un cuerpo rígido no cabe.",
                    )
                },
                visual="El agua cubre el suelo. Una abertura estrecha continúa al este.",
                heat="La sala está fría.",
                humidity="La humedad cala hasta los huesos. El agua corre hacia el este.",
                smell="El olor a moho es intenso.",
                impact="El suelo resbaladizo vibra bajo tus pasos. El muro oriental tiene una abertura estrecha.",
            ),
            "galeria": Room(
                key="galeria",
                name="Galería",
                exits={"oeste": "sala_humeda", "norte": "patio"},
                visual="Una galería larga termina en una reja abierta al norte.",
                heat="El aire se vuelve más cálido hacia el norte.",
                humidity="El suelo está casi seco.",
                smell="Un olor a humo llega desde el norte.",
                impact="Un corredor largo se extiende al norte y una abertura queda al oeste.",
            ),
            "patio": Room(
                key="patio",
                name="Patio interior",
                exits={"sur": "galeria", "oeste": "almacen", "norte": "salida"},
                visual="Un patio abierto. Una puerta exterior está al norte.",
                heat="El aire nocturno es frío; el exterior se siente más cálido.",
                humidity="La lluvia reciente dejó charcos.",
                smell="Percibes aire fresco y el olor de la lluvia.",
                impact="El eco se pierde hacia arriba. Una puerta grande está al norte.",
            ),
            "salida": Room(
                key="salida",
                name="Exterior",
                visual="La noche se extiende frente a ti. Por fin estás fuera.",
                heat="El aire libre te envuelve.",
                humidity="La humedad de la lluvia se posa sobre tu cuerpo.",
                smell="Hueles tierra mojada y libertad.",
                impact="El eco de la prisión queda atrás.",
                is_exit=True,
            ),
        }

        rooms["patio"].barriers["norte"] = Barrier(
            attribute="strength",
            minimum=EXTERIOR_DOOR_STRENGTH_REQUIRED,
            description="La puerta exterior está atascada y requiere fuerza para abrirse.",
        )
        return rooms
