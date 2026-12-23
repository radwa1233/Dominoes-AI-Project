import random
from domino import Domino


class Deck:
    def __init__(self):
        # all 28 tiles, from [0|0] to [6|6] without repeats
        self.tiles = [Domino(i, j) for i in range(7) for j in range(i, 7)]
        random.shuffle(self.tiles)

    def deal(self, n=7):
        hand = self.tiles[:n]
        self.tiles = self.tiles[n:]
        return hand

    def draw(self):
        # take one tile from the boneyard, None if it is empty
        if self.tiles:
            return self.tiles.pop()
        return None

    def size(self):
        return len(self.tiles)
