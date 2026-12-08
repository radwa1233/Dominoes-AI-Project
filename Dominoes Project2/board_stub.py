# temporary Board so the Engine can work until board.py from #2 is ready
from domino import Move


class Board:
    def __init__(self):
        self.chain = []  # tiles on the table, from left to right

    def ends(self):
        if not self.chain:
            return None
        return (self.chain[0].left, self.chain[-1].right)

    def legal_moves(self, hand):
        if not self.chain:
            return [Move(t, None) for t in hand]
        left, right = self.ends()
        moves = []
        for t in hand:
            if left in (t.left, t.right):
                moves.append(Move(t, "left"))
            if right in (t.left, t.right):
                moves.append(Move(t, "right"))
        return moves

    def place(self, move):
        t = move.tile
        if move.side is None:
            self.chain.append(t)
        elif move.side == "left":
            if t.right != self.chain[0].left:
                t = t.flip()
            self.chain.insert(0, t)
        else:
            if t.left != self.chain[-1].right:
                t = t.flip()
            self.chain.append(t)
