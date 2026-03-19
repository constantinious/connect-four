"""
ai.py — Connect Four AI using Minimax with Alpha-Beta Pruning

Minimax: the AI imagines all possible future moves, assumes the player
plays optimally, and picks the move that leads to the best outcome for itself.

Alpha-Beta Pruning: skips branches that can't possibly affect the result,
making the search much faster without changing the outcome.
"""

import math
from board import (
    EMPTY, PLAYER, AI,
    get_valid_columns, get_next_open_row, drop_piece,
    check_winner, is_board_full
)

# Default depth — overridden by the difficulty setting chosen in the menu.
DEFAULT_DEPTH = 5


def score_window(window, piece):
    """
    Scores a group of 4 consecutive cells (a 'window').
    Higher score = better position for `piece`.
    """
    opponent = PLAYER if piece == AI else AI
    score = 0

    fours  = window.count(piece)
    threes = window.count(piece)
    twos   = window.count(piece)
    empties = window.count(EMPTY)

    if window.count(piece) == 4:
        score += 100
    elif window.count(piece) == 3 and empties == 1:
        score += 5
    elif window.count(piece) == 2 and empties == 2:
        score += 2

    # Penalise if opponent is close to winning
    if window.count(opponent) == 3 and empties == 1:
        score -= 4

    return score


def score_board(board, piece):
    """
    Scores the entire board for `piece` by scanning all possible windows.
    Center columns are also preferred (more winning combinations pass through them).
    """
    from board import ROWS, COLS
    score = 0

    # Prefer the center column
    center_col = [board[r][COLS // 2] for r in range(ROWS)]
    score += center_col.count(piece) * 3

    # Horizontal windows
    for r in range(ROWS):
        for c in range(COLS - 3):
            window = [board[r][c + i] for i in range(4)]
            score += score_window(window, piece)

    # Vertical windows
    for r in range(ROWS - 3):
        for c in range(COLS):
            window = [board[r + i][c] for i in range(4)]
            score += score_window(window, piece)

    # Diagonal (bottom-left to top-right)
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            window = [board[r + i][c + i] for i in range(4)]
            score += score_window(window, piece)

    # Diagonal (top-left to bottom-right)
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            window = [board[r - i][c + i] for i in range(4)]
            score += score_window(window, piece)

    return score


def is_terminal(board):
    """Returns True if the game is over (win or draw)."""
    return check_winner(board, PLAYER) or check_winner(board, AI) or is_board_full(board)


def minimax(board, depth, alpha, beta, maximising):
    """
    Minimax with Alpha-Beta Pruning.

    - depth: how many more moves to look ahead
    - alpha: best score the maximiser (AI) is guaranteed so far
    - beta:  best score the minimiser (Player) is guaranteed so far
    - maximising: True when it's the AI's turn

    Returns (best_column, best_score).
    """
    valid_cols = get_valid_columns(board)
    terminal = is_terminal(board)

    # Base cases: game over or depth limit reached
    if terminal:
        if check_winner(board, AI):
            return (None, 1_000_000)
        elif check_winner(board, PLAYER):
            return (None, -1_000_000)
        else:
            return (None, 0)  # Draw

    if depth == 0:
        return (None, score_board(board, AI))

    if maximising:
        best_score = -math.inf
        best_col = valid_cols[0]

        for col in valid_cols:
            row = get_next_open_row(board, col)
            # Make a copy so we don't modify the real board
            board_copy = [r[:] for r in board]
            drop_piece(board_copy, row, col, AI)

            _, score = minimax(board_copy, depth - 1, alpha, beta, False)

            if score > best_score:
                best_score = score
                best_col = col

            alpha = max(alpha, score)
            if alpha >= beta:
                break  # Beta cut-off — prune remaining branches

        return best_col, best_score

    else:  # Minimising (player's turn in simulation)
        best_score = math.inf
        best_col = valid_cols[0]

        for col in valid_cols:
            row = get_next_open_row(board, col)
            board_copy = [r[:] for r in board]
            drop_piece(board_copy, row, col, PLAYER)

            _, score = minimax(board_copy, depth - 1, alpha, beta, True)

            if score < best_score:
                best_score = score
                best_col = col

            beta = min(beta, score)
            if alpha >= beta:
                break  # Alpha cut-off — prune remaining branches

        return best_col, best_score


def get_ai_move(board, depth=DEFAULT_DEPTH):
    """Returns the column the AI has chosen to play."""
    col, _ = minimax(board, depth, -math.inf, math.inf, True)
    return col
