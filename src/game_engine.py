from deck import Deck
from player import Player


class GameEngine:
    """Manage turns and scoring using the project's Board API."""

    def __init__(self, board):
        self.board = board
        self.deck = Deck()
        self.players = [Player("You"), Player("Computer")]
        self.current = 0
        self.pass_count = 0
        self.game_over = False
        self.reason = None  # "domino" or "blocked"
        self.winner = None  # 0, 1, or None for a draw
        self.score = 0
        self.setup()

    def setup(self):
        for player in self.players:
            player.hand = self.deck.deal(7)

        # A highest double starts. If neither hand has a double, the
        # highest-pip tile starts.
        best_tiles = [
            max(player.hand, key=lambda tile: (tile.is_double(), tile.pips()))
            for player in self.players
        ]
        best_keys = [(tile.is_double(), tile.pips()) for tile in best_tiles]
        self.current = 0 if best_keys[0] >= best_keys[1] else 1

        first_tile = best_tiles[self.current]
        if not self.board.place(first_tile, "right"):
            raise RuntimeError("Could not place the starting tile")

        self.players[self.current].remove(first_tile)
        self.current = 1 - self.current

    def legal_moves(self):
        """Return moves as (tile, side) tuples, as Board.legal_moves does."""
        return self.board.legal_moves(self.players[self.current].hand)

    def play(self, move):
        if move not in self.legal_moves():
            raise ValueError("illegal move")

        tile, side = move
        if not self.board.place(tile, side):
            raise ValueError("illegal move")

        self.players[self.current].remove(tile)
        self.pass_count = 0
        self.next_turn()

    def draw_tile(self):
        if self.legal_moves() or self.deck.size() == 0:
            raise ValueError("cannot draw now")

        tile = self.deck.draw()
        if tile is None:
            raise ValueError("cannot draw from an empty deck")

        self.players[self.current].add(tile)
        return tile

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
        for player_index, player in enumerate(self.players):
            if player.count() == 0:
                other_player = self.players[1 - player_index]
                self.finish("domino", player_index, other_player.total_pips())
                return

        if self.pass_count >= 2:
            player_pips = [player.total_pips() for player in self.players]
            if player_pips[0] == player_pips[1]:
                self.finish("blocked", None, 0)
            elif player_pips[0] < player_pips[1]:
                self.finish("blocked", 0, player_pips[1] - player_pips[0])
            else:
                self.finish("blocked", 1, player_pips[0] - player_pips[1])

    def finish(self, reason, winner, score):
        self.game_over = True
        self.reason = reason
        self.winner = winner
        self.score = score

    def get_visible_state(self):
        """Return the current player's hand and public game state only."""
        me = self.players[self.current]
        opponent = self.players[1 - self.current]
        return {
            "my_hand": list(me.hand),
            "board": list(self.board.tiles),
            "ends": self.board.get_ends(),
            "opponent_count": opponent.count(),
            "boneyard_count": self.deck.size(),
            "legal_moves": self.legal_moves(),
        }

    def play_turn(self, choose):
        """Take a full turn using choose(state) to select a legal move."""
        while not self.legal_moves() and self.deck.size() > 0:
            self.draw_tile()

        if not self.legal_moves():
            self.pass_turn()
            return None

        move = choose(self.get_visible_state())
        self.play(move)
        return move
