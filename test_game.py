import unittest

from corpse import Corpse
from events import ActionOutcome
from game_state import GameState
from prision import Barrier, Prison


class GameStateTests(unittest.TestCase):
    def test_corpse_attribute_ratings_are_limited_to_configured_scale(self) -> None:
        for rating in (0, 4):
            with self.subTest(rating=rating):
                with self.assertRaises(ValueError):
                    Corpse(
                        key="test",
                        name="Test",
                        strength=rating,
                        agility=2,
                        senses=(),
                        description="Test profile",
                    )

    def test_barrier_requirement_must_fit_attribute_scale(self) -> None:
        with self.assertRaises(ValueError):
            Barrier(
                attribute="strength",
                minimum=4,
                description="Impossible requirement",
            )

    def test_skeleton_cannot_open_heavy_door(self) -> None:
        game = GameState()
        game.move("norte")
        game.move("este")

        message = game.move("este")

        self.assertEqual(message.outcome, ActionOutcome.BARRIER_BLOCKED)
        self.assertIn("puerta pesada", message.detail)
        self.assertEqual(game.current_room_key, "almacen")

    def test_zombie_can_escape_through_heavy_door(self) -> None:
        game = GameState()
        game.possess("zombi")
        game.move("norte")
        game.move("este")
        game.move("este")

        message = game.move("norte")

        self.assertTrue(game.won)
        self.assertEqual(message.outcome, ActionOutcome.ESCAPED)

    def test_escaped_game_rejects_further_moves_and_possession(self) -> None:
        game = GameState()
        game.possess("zombi")
        game.move("norte")
        game.move("este")
        game.move("este")
        game.move("norte")
        escaped_room = game.current_room_key

        move_message = game.move("sur")
        possession_message = game.possess("esqueleto")

        self.assertEqual(move_message.outcome, ActionOutcome.TERMINAL)
        self.assertEqual(possession_message.outcome, ActionOutcome.TERMINAL)
        self.assertEqual(game.current_room_key, escaped_room)
        self.assertTrue(game.won)

    def test_invalid_direction_does_not_count_as_blocked_movement(self) -> None:
        game = GameState()

        message = game.move("arriba y abajo")

        self.assertEqual(message.outcome, ActionOutcome.INVALID_DIRECTION)
        self.assertEqual(game.current_room_key, "celda")

    def test_skeleton_route_requires_switching_body_for_final_door(self) -> None:
        game = GameState()
        game.move("norte")
        game.move("norte")
        game.move("este")
        game.move("norte")

        blocked_message = game.move("norte")
        switch_message = game.possess("cadáver fresco")
        exit_message = game.move("norte")

        self.assertEqual(blocked_message.outcome, ActionOutcome.BARRIER_BLOCKED)
        self.assertIn("requiere fuerza", blocked_message.detail)
        self.assertEqual(switch_message.outcome, ActionOutcome.POSSESSED)
        self.assertEqual(switch_message.subject, "Cadáver fresco")
        self.assertTrue(game.won)
        self.assertEqual(exit_message.outcome, ActionOutcome.ESCAPED)

    def test_skeleton_can_pass_through_narrow_opening(self) -> None:
        game = GameState()
        game.move("norte")
        game.move("norte")

        message = game.move("este")

        self.assertEqual(message.outcome, ActionOutcome.MOVED)
        self.assertEqual(game.current_room_key, "galeria")

    def test_zombie_cannot_pass_through_narrow_opening(self) -> None:
        game = GameState()
        game.possess("zombi")
        game.move("norte")
        game.move("norte")

        message = game.move("este")

        self.assertEqual(message.outcome, ActionOutcome.BARRIER_BLOCKED)
        self.assertIn("cuerpo rígido no cabe", message.detail)
        self.assertEqual(game.current_room_key, "sala_humeda")

    def test_senses_filter_room_description(self) -> None:
        game = GameState()
        skeleton_description = "\n".join(game.observe())

        game.possess("zombi")
        zombie_description = "\n".join(game.observe())

        self.assertIn("barrotes vibran", skeleton_description)
        self.assertIn("puerta de barrotes", zombie_description)
        self.assertIn("frío", zombie_description)

    def test_fresh_corpse_senses_humidity(self) -> None:
        game = GameState()
        game.possess("cadáver fresco")
        game.move("norte")
        description = game.move("norte")

        self.assertIn("humedad", "\n".join(description.observations))
        self.assertIn("moho", "\n".join(description.observations))

    def test_prison_connections_reference_existing_rooms(self) -> None:
        prison = Prison()
        opposite_directions = {
            "norte": "sur",
            "sur": "norte",
            "este": "oeste",
            "oeste": "este",
        }

        for room in prison.rooms.values():
            for direction, destination in room.exits.items():
                self.assertIn(destination, prison.rooms)
                if not prison.rooms[destination].is_exit:
                    self.assertEqual(
                        prison.rooms[destination].exits.get(
                            opposite_directions[direction]
                        ),
                        room.key,
                    )
            self.assertLessEqual(room.barriers.keys(), room.exits.keys())


if __name__ == "__main__":
    unittest.main()
