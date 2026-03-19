# Connect Four — Human vs AI

A classic Connect Four game built in Python with a Minimax AI opponent.

## Features
- Graphical interface using Pygame
- AI opponent powered by **Minimax with Alpha-Beta Pruning**
- Hover preview to see where your piece will land
- Restart at any time by pressing `R`

## How to play
- Click any column to drop your piece (red)
- The AI (yellow) responds automatically
- First to connect four in a row (horizontal, vertical, or diagonal) wins

## Run

```bash
pip install pygame
python3 game.py
```

## Project structure

| File | Purpose |
|------|---------|
| `board.py` | Board data structure, move validation, win detection |
| `ai.py` | Minimax algorithm with Alpha-Beta Pruning |
| `game.py` | Pygame window, rendering, game loop |

## AI explained

The AI uses the **Minimax algorithm**: it simulates all possible future moves up to a set depth (5 moves ahead), assumes the human always plays optimally, and picks the move that leads to the best outcome for itself.

**Alpha-Beta Pruning** speeds this up by skipping branches that can't possibly influence the final decision — the AI reaches the same result but much faster.
