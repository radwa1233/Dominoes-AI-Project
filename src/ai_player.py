from heuristic import score_move


class AIPlayer:
    def __init__(self, name="AI"):
        self.name = name
        self.hand = []

    def draw_from_deck(self, deck, count=1):
        drawn = []
        for _ in range(count):
            tile = deck.draw() if hasattr(deck, "draw") else None
            if tile is None:
                break
            self.hand.append(tile)
            drawn.append(tile)
        return drawn

    def get_legal_moves(self, board):
        ends = board.get_ends()
        moves = []

        for tile in self.hand:
            if ends == (None, None):
                moves.append((tile, "left"))
                continue

            left_end, right_end = ends
            if left_end is not None and tile.can_play_on(left_end) if hasattr(tile, "can_play_on") else (left_end in (tile.left, tile.right)):
                moves.append((tile, "left"))
            if right_end is not None and tile.can_play_on(right_end) if hasattr(tile, "can_play_on") else (right_end in (tile.left, tile.right)):
                moves.append((tile, "right"))

        return moves

    def rank_moves(self, board, boneyard_count=0):
        ranked = []
        for tile, side in self.get_legal_moves(board):
            s = score_move(tile, side, self.hand, board, boneyard_count)
            ranked.append((s, tile, side))

        ranked.sort(key=lambda item: item[0], reverse=True)
        return ranked

    def choose_move(self, board, boneyard_count=0):
        ranked = self.rank_moves(board, boneyard_count)
        if not ranked:
            return None
        _, best_tile, best_side = ranked[0]
        return (best_tile, best_side)

    def play_move(self, board, move):
        if move is None:
            return False
        tile, side = move
        if tile in self.hand:
            self.hand.remove(tile)
        if hasattr(board, "place_tile"):
            board.place_tile(tile, side)
        return True