"""
game.py — Connect Four: main entry point
Handles the Pygame window, rendering, and game loop.
"""

import sys
import pygame
from board import (
    create_board, drop_piece, get_next_open_row,
    is_valid_column, check_winner, is_board_full,
    ROWS, COLS, EMPTY, PLAYER, AI
)
from ai import get_ai_move

# ── Colours ──────────────────────────────────────────────────────────────────
BLUE       = (30,  100, 200)
BLACK      = (10,   10,  10)
RED        = (220,  50,  50)   # Player
YELLOW     = (240, 200,  30)   # AI
WHITE      = (240, 240, 240)
DARK_GREY  = (30,   30,  30)
LIGHT_GREY = (180, 180, 180)

# ── Layout ───────────────────────────────────────────────────────────────────
CELL_SIZE   = 100
RADIUS      = CELL_SIZE // 2 - 6
BOARD_W     = COLS * CELL_SIZE
BOARD_H     = ROWS * CELL_SIZE
HEADER_H    = CELL_SIZE          # space above the board for status text
WINDOW_W    = BOARD_W
WINDOW_H    = BOARD_H + HEADER_H


def draw_board(surface, board, font):
    """Renders the board grid and all placed pieces."""
    # Board background
    pygame.draw.rect(surface, BLUE, (0, HEADER_H, BOARD_W, BOARD_H))

    for r in range(ROWS):
        for c in range(COLS):
            cx = c * CELL_SIZE + CELL_SIZE // 2
            cy = HEADER_H + r * CELL_SIZE + CELL_SIZE // 2

            # Determine circle colour
            piece = board[r][c]
            if piece == PLAYER:
                colour = RED
            elif piece == AI:
                colour = YELLOW
            else:
                colour = BLACK

            pygame.draw.circle(surface, colour, (cx, cy), RADIUS)


def draw_header(surface, message, colour, font):
    """Renders the status message in the header area."""
    pygame.draw.rect(surface, DARK_GREY, (0, 0, WINDOW_W, HEADER_H))
    text = font.render(message, True, colour)
    text_rect = text.get_rect(center=(WINDOW_W // 2, HEADER_H // 2))
    surface.blit(text, text_rect)


def draw_hover(surface, col, font):
    """Shows a preview piece above the column the mouse is hovering over."""
    cx = col * CELL_SIZE + CELL_SIZE // 2
    cy = HEADER_H // 2
    pygame.draw.circle(surface, RED, (cx, cy), RADIUS)


def main():
    pygame.init()
    surface = pygame.display.set_mode((WINDOW_W, WINDOW_H))
    pygame.display.set_caption("Connect Four — Human vs AI")

    font_large = pygame.font.SysFont("Arial", 36, bold=True)
    font_small = pygame.font.SysFont("Arial", 24)

    board = create_board()
    game_over = False
    player_turn = True   # True = human's turn, False = AI's turn
    hover_col = COLS // 2

    draw_header(surface, "Your turn — click a column", WHITE, font_large)
    draw_board(surface, board, font_large)
    pygame.display.flip()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # Track mouse hover for the preview piece
            if event.type == pygame.MOUSEMOTION and not game_over and player_turn:
                hover_col = event.pos[0] // CELL_SIZE
                hover_col = max(0, min(COLS - 1, hover_col))

                surface.fill(DARK_GREY)
                draw_board(surface, board, font_large)
                draw_header(surface, "Your turn — click a column", WHITE, font_large)
                draw_hover(surface, hover_col, font_large)
                pygame.display.flip()

            # Player click
            if event.type == pygame.MOUSEBUTTONDOWN and not game_over and player_turn:
                col = event.pos[0] // CELL_SIZE
                col = max(0, min(COLS - 1, col))

                if is_valid_column(board, col):
                    row = get_next_open_row(board, col)
                    drop_piece(board, row, col, PLAYER)

                    surface.fill(DARK_GREY)
                    draw_board(surface, board, font_large)

                    if check_winner(board, PLAYER):
                        draw_header(surface, "You win! Press R to restart.", RED, font_large)
                        game_over = True
                    elif is_board_full(board):
                        draw_header(surface, "Draw! Press R to restart.", LIGHT_GREY, font_large)
                        game_over = True
                    else:
                        draw_header(surface, "AI is thinking...", YELLOW, font_large)
                        player_turn = False

                    pygame.display.flip()

            # Restart with R key
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    board = create_board()
                    game_over = False
                    player_turn = True
                    surface.fill(DARK_GREY)
                    draw_board(surface, board, font_large)
                    draw_header(surface, "Your turn — click a column", WHITE, font_large)
                    pygame.display.flip()

        # AI move (runs outside the event loop so the screen updates first)
        if not player_turn and not game_over:
            pygame.time.wait(400)   # brief pause so it feels natural

            col = get_ai_move(board)
            row = get_next_open_row(board, col)
            drop_piece(board, row, col, AI)

            surface.fill(DARK_GREY)
            draw_board(surface, board, font_large)

            if check_winner(board, AI):
                draw_header(surface, "AI wins! Press R to restart.", YELLOW, font_large)
                game_over = True
            elif is_board_full(board):
                draw_header(surface, "Draw! Press R to restart.", LIGHT_GREY, font_large)
                game_over = True
            else:
                draw_header(surface, "Your turn — click a column", WHITE, font_large)

            pygame.display.flip()
            player_turn = True


if __name__ == "__main__":
    main()
