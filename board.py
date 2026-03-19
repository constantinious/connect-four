"""
board.py — Connect Four board logic
Handles the grid, moves, and win detection. No UI here.
"""

ROWS = 6
COLS = 7
EMPTY = 0
PLAYER = 1
AI = 2


def create_board():
    """Returns a fresh 6x7 board filled with zeros."""
    return [[EMPTY] * COLS for _ in range(ROWS)]


def is_valid_column(board, col):
    """A column is valid if the top cell is still empty."""
    return board[0][col] == EMPTY


def get_valid_columns(board):
    """Returns list of columns where a piece can be dropped."""
    return [c for c in range(COLS) if is_valid_column(board, c)]


def get_next_open_row(board, col):
    """Returns the lowest empty row in a given column (pieces fall down)."""
    for row in range(ROWS - 1, -1, -1):
        if board[row][col] == EMPTY:
            return row


def drop_piece(board, row, col, piece):
    """Places a piece on the board."""
    board[row][col] = piece


def check_winner(board, piece):
    """Returns True if the given piece has four in a row anywhere."""
    # Horizontal
    for r in range(ROWS):
        for c in range(COLS - 3):
            if all(board[r][c + i] == piece for i in range(4)):
                return True

    # Vertical
    for r in range(ROWS - 3):
        for c in range(COLS):
            if all(board[r + i][c] == piece for i in range(4)):
                return True

    # Diagonal (bottom-left to top-right)
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if all(board[r + i][c + i] == piece for i in range(4)):
                return True

    # Diagonal (top-left to bottom-right)
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            if all(board[r - i][c + i] == piece for i in range(4)):
                return True

    return False


def is_board_full(board):
    """Returns True if no moves are left."""
    return len(get_valid_columns(board)) == 0


def print_board(board):
    """Prints the board to the terminal (useful for debugging)."""
    symbols = {EMPTY: ".", PLAYER: "X", AI: "O"}
    for row in board:
        print(" ".join(symbols[cell] for cell in row))
    print(" ".join(str(i) for i in range(COLS)))
    print()
