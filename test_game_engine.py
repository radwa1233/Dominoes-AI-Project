import random
import unittest
from board_stub import Board
from domino import Domino, Move
from game_engine import GameEngine


def random_choice(state):
    return random.choice(state["legal_moves"])


class TestGameEngine(unittest.TestCase):
    def test_setup(self):
        e = GameEngine(Board())
        self.assertEqual(len(e.board.chain), 1)
        self.assertEqual(e.deck.size(), 14)
        self.assertEqual(sorted(p.count() for p in e.players), [6, 7])

    def test_starter_has_biggest_double(self):
        for _ in range(50):
            e = GameEngine(Board())
            first = e.board.chain[0]
            for p in e.players:
                for t in p.hand:
                    self.assertTrue((first.is_double(), first.pips()) >= (t.is_double(), t.pips()))

    def test_illegal_move_rejected(self):
        e = GameEngine(Board())
        with self.assertRaises(ValueError):
            e.play(Move(Domino(0, 0), "left"))

    def test_visible_state_hides_opponent_hand(self):
        e = GameEngine(Board())
        state = e.get_visible_state()
        opp = e.players[1 - e.current]
        self.assertNotIn("opponent_hand", state)
        self.assertEqual(state["opponent_count"], opp.count())
        for t in opp.hand:
            self.assertNotIn(t, state["my_hand"])

    def test_win_by_empty_hand(self):
        e = GameEngine(Board())
        e.players[0].hand = []
        e.players[1].hand = [Domino(6, 6), Domino(1, 2)]
        e.check_game_over()
        self.assertTrue(e.game_over)
        self.assertEqual((e.winner, e.score), (0, 15))

    def test_blocked_lower_pips_wins(self):
        e = GameEngine(Board())
        e.players[0].hand = [Domino(1, 1)]
        e.players[1].hand = [Domino(6, 5)]
        e.pass_count = 2
        e.check_game_over()
        self.assertEqual((e.reason, e.winner, e.score), ("blocked", 0, 9))

    def test_blocked_draw(self):
        e = GameEngine(Board())
        e.players[0].hand = [Domino(1, 2)]
        e.players[1].hand = [Domino(0, 3)]
        e.pass_count = 2
        e.check_game_over()
        self.assertEqual((e.winner, e.score), (None, 0))

    def test_full_random_games(self):
        for _ in range(300):
            e = GameEngine(Board())
            turns = 0
            while not e.game_over:
                e.play_turn(random_choice)
                turns += 1
                self.assertLess(turns, 200)
            total = e.players[0].count() + e.players[1].count() + e.deck.size() + len(e.board.chain)
            self.assertEqual(total, 28)

    def test_chain_is_valid(self):
        for _ in range(100):
            e = GameEngine(Board())
            while not e.game_over:
                e.play_turn(random_choice)
            c = e.board.chain
            for a, b in zip(c, c[1:]):
                self.assertEqual(a.right, b.left)


if __name__ == "__main__":
    unittest.main()
