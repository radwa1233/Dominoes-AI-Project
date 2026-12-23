class Board:

    def __init__(self):
        self.tiles = []

    def get_ends(self):
        if not self.tiles:
            return None, None

        left = self.tiles[0].left
        right = self.tiles[-1].right

        return left, right

    def can_play(self, tile, side):
        if side not in ("left", "right"):
            return False

        if not self.tiles:
            return True

        left, right = self.get_ends()

        if side == "left":
            return left in (tile.left, tile.right)

        return right in (tile.left, tile.right)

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

    def has_move(self, hand):
        for tile in hand:
            if self.can_play(tile, "left") or self.can_play(tile, "right"):
                return True

        return False
