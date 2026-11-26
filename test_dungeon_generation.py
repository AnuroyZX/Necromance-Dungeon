import contextlib
import io
import random
import unittest

from pruebas import DungeonGenerator


class DungeonGeneratorTests(unittest.TestCase):
    def make_generator(self, seed: int) -> DungeonGenerator:
        return DungeonGenerator(
            grid_size=5,
            room_count=10,
            seed=seed,
            start=(1, 0),
        )

    def test_same_seed_generates_same_connected_map(self) -> None:
        rooms = self.make_generator(seed=17).generate()

        self.assertEqual(rooms, self.make_generator(seed=17).generate())
        self.assertEqual(len(rooms), 10)
        self.assertIn((1, 0), rooms)
        self.assertEqual(self.reachable_rooms(rooms), rooms)

    def test_generation_is_silent_and_does_not_consume_global_random_state(self) -> None:
        output = io.StringIO()
        random_state = random.getstate()
        with contextlib.redirect_stdout(output):
            rooms = self.make_generator(seed=29).generate()

        self.assertEqual(output.getvalue(), "")
        self.assertEqual(random.getstate(), random_state)
        self.assertEqual(rooms, self.make_generator(seed=29).generate())

    def test_invalid_room_count_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            DungeonGenerator(
                grid_size=3,
                room_count=10,
                seed=1,
                start=(0, 0),
            )

    def test_seed_sweep_preserves_room_count_and_connectivity(self) -> None:
        for seed in range(100):
            rooms = self.make_generator(seed).generate()

            self.assertEqual(len(rooms), 10)
            self.assertEqual(self.reachable_rooms(rooms), rooms)

    @staticmethod
    def reachable_rooms(rooms: set[tuple[int, int]]) -> set[tuple[int, int]]:
        start = next(iter(rooms))
        visited = {start}
        pending = [start]

        while pending:
            x, y = pending.pop()
            neighbors = {
                (x - 1, y),
                (x + 1, y),
                (x, y - 1),
                (x, y + 1),
            }
            for neighbor in neighbors & rooms - visited:
                visited.add(neighbor)
                pending.append(neighbor)

        return visited


if __name__ == "__main__":
    unittest.main()
