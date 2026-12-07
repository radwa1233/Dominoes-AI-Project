
import unittest
from domino import Domino
from board import Board


class TestBoard(unittest.TestCase):

    def setUp(self):
        self.board = Board()
        self.board.tiles = [Domino(2, 4), Domino(4, 6)]

    def test_get_ends(self):
        self.assertEqual(self.board.get_ends(), (2, 6))

    def test_place_with_flip(self):
        tile = Domino(1, 6)
        self.assertTrue(self.board.place(tile, "right"))
        self.assertEqual(self.board.get_ends(), (2, 1))

    def test_invalid_move(self):
        old_board = self.board.tiles.copy()
        self.assertFalse(self.board.place(Domino(3, 5), "right"))
        self.assertEqual(self.board.tiles, old_board)

    def test_legal_moves(self):
        hand = [Domino(2, 5), Domino(6, 1), Domino(3, 3)]
        moves = self.board.legal_moves(hand)
        self.assertEqual(len(moves), 2)
        self.assertTrue(self.board.has_move(hand))


if __name__ == "__main__":
    unittest.main()
