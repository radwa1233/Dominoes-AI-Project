import random
import unittest

from board import Board
from domino import Domino
from game_engine import GameEngine


def random_choice(state):
    return random.choice(state["legal_moves"])


class TestGameEngine(unittest.TestCase):
    def test_setup(self):
        engine = GameEngine(Board())
        self.assertEqual(len(engine.board.tiles), 1)
        self.assertEqual(engine.deck.size(), 14)
        self.assertEqual(sorted(player.count() for player in engine.players), [6, 7])

    def test_starter_has_biggest_double(self):
        for _ in range(50):
            engine = GameEngine(Board())
            first = engine.board.tiles[0]
            for player in engine.players:
                for tile in player.hand:
                    self.assertGreaterEqual(
                        (first.is_double(), first.pips()),
                        (tile.is_double(), tile.pips()),
                    )

    def test_illegal_move_rejected(self):
        engine = GameEngine(Board())
        with self.assertRaises(ValueError):
            engine.play((Domino(7, 7), "left"))

    def test_visible_state_hides_opponent_hand(self):
        engine = GameEngine(Board())
        state = engine.get_visible_state()
        opponent = engine.players[1 - engine.current]
        self.assertNotIn("opponent_hand", state)
        self.assertEqual(state["opponent_count"], opponent.count())
        for tile in opponent.hand:
            self.assertNotIn(tile, state["my_hand"])

    def test_win_by_empty_hand(self):
        engine = GameEngine(Board())
        engine.players[0].hand = []
        engine.players[1].hand = [Domino(6, 6), Domino(1, 2)]
        engine.check_game_over()
        self.assertTrue(engine.game_over)
        self.assertEqual((engine.winner, engine.score), (0, 15))

    def test_blocked_lower_pips_wins(self):
        engine = GameEngine(Board())
        engine.players[0].hand = [Domino(1, 1)]
        engine.players[1].hand = [Domino(6, 5)]
        engine.pass_count = 2
        engine.check_game_over()
        self.assertEqual((engine.reason, engine.winner, engine.score), ("blocked", 0, 9))

    def test_blocked_draw(self):
        engine = GameEngine(Board())
        engine.players[0].hand = [Domino(1, 2)]
        engine.players[1].hand = [Domino(0, 3)]
        engine.pass_count = 2
        engine.check_game_over()
        self.assertEqual((engine.winner, engine.score), (None, 0))

    def test_full_random_games(self):
        for _ in range(300):
            engine = GameEngine(Board())
            turns = 0
            while not engine.game_over:
                engine.play_turn(random_choice)
                turns += 1
                self.assertLess(turns, 200)
            total_tiles = (
                engine.players[0].count()
                + engine.players[1].count()
                + engine.deck.size()
                + len(engine.board.tiles)
            )
            self.assertEqual(total_tiles, 28)

    def test_chain_is_valid(self):
        for _ in range(100):
            engine = GameEngine(Board())
            while not engine.game_over:
                engine.play_turn(random_choice)
            tiles = engine.board.tiles
            for first, second in zip(tiles, tiles[1:]):
                self.assertEqual(first.right, second.left)


if __name__ == "__main__":
    unittest.main()
