class Domino:
    def __init__(self, left, right):
        self.left = left
        self.right = right

    def pips(self):
        return self.left + self.right

    def is_double(self):
        return self.left == self.right

    def flip(self):
        # returns a new tile with the sides swapped
        return Domino(self.right, self.left)

    # [3|5] and [5|3] are the same tile
    def __eq__(self, other):
        return sorted([self.left, self.right]) == sorted([other.left, other.right])

    def __hash__(self):
        return hash(tuple(sorted([self.left, self.right])))

    def __repr__(self):
        return f"[{self.left}|{self.right}]"


class Move:
    def __init__(self, tile, side=None):
        self.tile = tile
        self.side = side  # "left", "right", or None for the first tile

    def __eq__(self, other):
        return self.tile == other.tile and self.side == other.side

    def __repr__(self):
        return f"{self.tile}->{self.side}"
