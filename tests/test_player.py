import unittest
from domino import Domino
from player import Player


class TestPlayer(unittest.TestCase):
    def test_add_and_count(self):
        p = Player("Ali")
        p.add(Domino(1, 2))
        self.assertEqual(p.count(), 1)

    def test_remove_flipped_tile(self):
        p = Player("Ali", [Domino(3, 5), Domino(0, 0)])
        p.remove(Domino(5, 3))
        self.assertEqual(p.count(), 1)

    def test_total_pips(self):
        p = Player("Ali", [Domino(3, 5), Domino(6, 6)])
        self.assertEqual(p.total_pips(), 20)


if __name__ == "__main__":
    unittest.main()
