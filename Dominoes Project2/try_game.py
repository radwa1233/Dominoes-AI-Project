import random
from board_stub import Board
from game_engine import GameEngine

e = GameEngine(Board())
print("First tile:", e.board.chain[0])

while not e.game_over:
    who = e.players[e.current].name
    move = e.play_turn(lambda s: random.choice(s["legal_moves"]))
    print(who, "played" if move else "passed", move if move else "")

print("Table:", e.board.chain)
print("Winner:", e.players[e.winner].name if e.winner is not None else "Draw")
print("Score:", e.score, "| ended by:", e.reason)