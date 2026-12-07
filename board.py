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
