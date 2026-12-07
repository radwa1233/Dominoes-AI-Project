
class Board:

    def __init__(self):
        self.tiles = []

    # Get the left and right ends of the board
    def get_ends(self):
        if not self.tiles:
            return None, None

        left = self.tiles[0].left
        right = self.tiles[-1].right

        return left, right

    # Check if a tile can be played
    def can_play(self, tile, side):
        if side not in ("left", "right"):
            return False

        if not self.tiles:
            return True

        left, right = self.get_ends()

        if side == "left":
            return left in (tile.left, tile.right)

        return right in (tile.left, tile.right)

    # Place a tile on the board
    def place(self, tile, side):
        if not self.can_play(tile, side):
            return False

        if not self.tiles:
            self.tiles.append(tile)
            return True

        left, right = self.get_ends()

        if side == "left":
            if tile.right == left:
                self.tiles.insert(0, tile)
            else:
                self.tiles.insert(0, tile.flip())

        else:
            if tile.left == right:
                self.tiles.append(tile)
            else:
                self.tiles.append(tile.flip())

        return True

    # Find all legal moves for a hand
    def legal_moves(self, hand):
        moves = []

        for tile in hand:
            if not self.tiles:
                moves.append((tile, "right"))
                continue

            if self.can_play(tile, "left"):
                moves.append((tile, "left"))

            if self.can_play(tile, "right"):
                moves.append((tile, "right"))

        return moves

    # Check if the player has any possible move
    def has_move(self, hand):
        for tile in hand:
            if self.can_play(tile, "left") or self.can_play(tile, "right"):
                return True

        return False


# Temporary test until domino.py is ready
if __name__ == "__main__":

    class TestTile:
        def __init__(self, left, right):
            self.left = left
            self.right = right

        def flip(self):
            return TestTile(self.right, self.left)

        def __repr__(self):
            return f"({self.left}, {self.right})"

    board = Board()

    board.tiles = [
        TestTile(2, 4),
        TestTile(4, 6)
    ]

    print("Initial board:", board.tiles)
    print("Board ends:", board.get_ends())

    # Test a valid move with flip
    tile = TestTile(1, 6)

    print("Can play right:", board.can_play(tile, "right"))
    print("Place right:", board.place(tile, "right"))
    print("Board after move:", board.tiles)

    # Test an invalid move
    wrong_tile = TestTile(3, 5)

    print("Invalid move:", board.place(wrong_tile, "right"))
    print("Board unchanged:", board.tiles)

    # Test legal moves
    hand = [
        TestTile(2, 5),
        TestTile(1, 1),
        TestTile(3, 4)
    ]

    print("Legal moves:", board.legal_moves(hand))
    print("Has move:", board.has_move(hand))
