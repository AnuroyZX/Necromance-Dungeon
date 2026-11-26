"""Estado del nigromante y selección del cadáver controlado."""

from dataclasses import dataclass, field

from corpse import CORPSES, Corpse


@dataclass
class Player:
    active_corpse_key: str = "esqueleto"
    known_corpses: dict[str, Corpse] = field(
        default_factory=lambda: dict(CORPSES)
    )

    @property
    def active_corpse(self) -> Corpse:
        return self.known_corpses[self.active_corpse_key]

    def possess(self, corpse_key: str) -> bool:
        if corpse_key not in self.known_corpses:
            return False
        self.active_corpse_key = corpse_key
        return True
