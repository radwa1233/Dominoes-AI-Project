import unittest
from domino import Domino


class TestDomino(unittest.TestCase):
    def test_pips(self):
        self.assertEqual(Domino(3, 5).pips(), 8)

    def test_is_double(self):
        self.assertTrue(Domino(4, 4).is_double())
        self.assertFalse(Domino(4, 5).is_double())

    def test_flip(self):
        t = Domino(3, 5)
        self.assertEqual((t.flip().left, t.flip().right), (5, 3))
        self.assertEqual(t.left, 3)  # original did not change

    def test_equal_after_flip(self):
        self.assertEqual(Domino(2, 6), Domino(6, 2))


if __name__ == "__main__":
    unittest.main()
