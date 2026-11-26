"""Generación procedural headless para experimentos y pruebas."""

import random


CARDINAL_OFFSETS = ((0, -1), (1, 0), (0, 1), (-1, 0))


class DungeonGenerator:
    def __init__(
        self,
        grid_size: int,
        room_count: int,
        seed: int,
        start: tuple[int, int],
    ) -> None:
        if grid_size < 1:
            raise ValueError("grid_size debe ser mayor que cero.")
        if room_count < 1 or room_count > grid_size * grid_size:
            raise ValueError("room_count debe caber dentro de la cuadrícula.")
        if not self._is_in_bounds(start, grid_size):
            raise ValueError("start debe estar dentro de la cuadrícula.")

        self.grid_size = grid_size
        self.room_count = room_count
        self.seed = seed
        self.start = start

    def generate(self) -> set[tuple[int, int]]:
        """Genera un conjunto reproducible de habitaciones conectadas."""
        rng = random.Random(self.seed)
        rooms = {self.start}
        frontier = set(self._neighbors(self.start))

        while len(rooms) < self.room_count:
            next_room = rng.choice(sorted(frontier))
            frontier.remove(next_room)
            rooms.add(next_room)
            frontier.update(set(self._neighbors(next_room)) - rooms)

        return rooms

    def _neighbors(self, position: tuple[int, int]) -> set[tuple[int, int]]:
        x, y = position
        return {
            (x + dx, y + dy)
            for dx, dy in CARDINAL_OFFSETS
            if 0 <= x + dx < self.grid_size and 0 <= y + dy < self.grid_size
        }

    @staticmethod
    def _is_in_bounds(position: tuple[int, int], grid_size: int) -> bool:
        x, y = position
        return 0 <= x < grid_size and 0 <= y < grid_size
