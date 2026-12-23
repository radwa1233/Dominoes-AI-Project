class Player:
    def __init__(self, name, hand=None):
        self.name = name
        self.hand = hand if hand else []

    def add(self, tile):
        self.hand.append(tile)

    def remove(self, tile):
        # works even if the tile is flipped, because of Domino.__eq__
        self.hand.remove(tile)

    def count(self):
        return len(self.hand)

    def total_pips(self):
        return sum(t.pips() for t in self.hand)
