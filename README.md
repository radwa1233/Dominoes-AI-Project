# Dominoes: player against computer

A dominoes game in Python with a window to play in. You play against the computer.

## Run it

Python 3 is enough, nothing to install. From this folder:

```sh
python src/main.py
```

## Test it

```sh
python -m unittest
```

One file only: `python -m unittest tests.test_board`

## What is where

| File | What it does |
|---|---|
| `src/main.py` | Starts the game and joins the parts |
| `src/domino.py`, `src/deck.py`, `src/player.py` | Task 1: the tiles, the deck and the players |
| `src/board.py` | Task 2: the board and the legal moves |
| `src/game_engine.py` | Task 3: the rules, the turns and the score |
| `src/ai_player.py`, `src/heuristic.py` | Task 4: how the computer picks a move |
| `src/gui_render.py` | Task 5: drawing the window |
| `src/gui_input.py` | Task 6: clicks and buttons |
| `tests/` | The tests, one file for each part |
