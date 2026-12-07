import unittest
from deck import Deck


class TestDeck(unittest.TestCase):
    def test_28_tiles_no_repeats(self):
        d = Deck()
        self.assertEqual(d.size(), 28)
        self.assertEqual(len(set(d.tiles)), 28)

    def test_deal(self):
        d = Deck()
        hand = d.deal(7)
        self.assertEqual(len(hand), 7)
        self.assertEqual(d.size(), 21)

    def test_draw_until_empty(self):
        d = Deck()
        d.deal(28)
        self.assertIsNone(d.draw())


if __name__ == "__main__":
    unittest.main()
