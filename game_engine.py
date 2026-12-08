from deck import Deck
from player import Player
from domino import Move


class GameEngine:
    def __init__(self, board):
        self.board = board
        self.deck = Deck()
        self.players = [Player("You"), Player("Computer")]
        self.current = 0
        self.pass_count = 0
        self.game_over = False
        self.reason = None   # "domino" or "blocked"
        self.winner = None   # 0, 1 or None (draw)
        self.score = 0
        self.setup()

    def setup(self):
        for p in self.players:
            p.hand = self.deck.deal(7)
        # the biggest double starts, if nobody has a double the biggest pips
        best = [max(p.hand, key=lambda t: (t.is_double(), t.pips())) for p in self.players]
        keys = [(t.is_double(), t.pips()) for t in best]
        self.current = 0 if keys[0] >= keys[1] else 1
        first = best[self.current]
        self.board.place(Move(first, None))
        self.players[self.current].remove(first)
        self.current = 1 - self.current

    def legal_moves(self):
        return self.board.legal_moves(self.players[self.current].hand)

    def play(self, move):
        if move not in self.legal_moves():
            raise ValueError("illegal move")
        self.board.place(move)
        self.players[self.current].remove(move.tile)
        self.pass_count = 0
        self.next_turn()

    def draw_tile(self):
        if self.legal_moves() or self.deck.size() == 0:
            raise ValueError("cannot draw now")
        self.players[self.current].add(self.deck.draw())

    def pass_turn(self):
        if self.legal_moves() or self.deck.size() > 0:
            raise ValueError("cannot pass now")
        self.pass_count += 1
        self.next_turn()

    def next_turn(self):
        self.check_game_over()
        if not self.game_over:
            self.current = 1 - self.current

    def check_game_over(self):
        for i, p in enumerate(self.players):
            if p.count() == 0:
                self.finish("domino", i, self.players[1 - i].total_pips())
                return
        if self.pass_count >= 2:
            a = self.players[0].total_pips()
            b = self.players[1].total_pips()
            if a == b:
                self.finish("blocked", None, 0)
            elif a < b:
                self.finish("blocked", 0, b - a)
            else:
                self.finish("blocked", 1, a - b)

    def finish(self, reason, winner, score):
        self.game_over = True
        self.reason = reason
        self.winner = winner
        self.score = score

    def get_visible_state(self):
        # only what the current player is allowed to see (no opponent hand)
        me = self.players[self.current]
        opp = self.players[1 - self.current]
        return {
            "my_hand": list(me.hand),
            "board": list(self.board.chain),
            "ends": self.board.ends(),
            "opponent_count": opp.count(),
            "boneyard_count": self.deck.size(),
            "legal_moves": self.legal_moves(),
        }

    def play_turn(self, choose):
        # full turn for a computer player: draw if needed, then play or pass
        while not self.legal_moves() and self.deck.size() > 0:
            self.draw_tile()
        if not self.legal_moves():
            self.pass_turn()
            return None
        move = choose(self.get_visible_state())
        self.play(move)
        return move
