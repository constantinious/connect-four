"""
game.py — Connect Four: main entry point
Handles the Pygame window, rendering, and game loop.

Screens:
  MENU    — difficulty selector
  PLAYING — human vs AI
"""

import sys
import math
import struct
import pygame
from board import (
    create_board, drop_piece, get_next_open_row,
    is_valid_column, check_winner, is_board_full,
    ROWS, COLS, EMPTY, PLAYER, AI
)
from ai import get_ai_move

# ── Colours ───────────────────────────────────────────────────────────────────
BLUE        = (30,  100, 200)
BLACK       = (10,   10,  10)
RED         = (220,  50,  50)    # Player
YELLOW      = (240, 200,  30)    # AI
WHITE       = (240, 240, 240)
DARK_GREY   = (30,   30,  30)
LIGHT_GREY  = (180, 180, 180)
GREEN       = (60,  180,  75)

# ── Layout ────────────────────────────────────────────────────────────────────
CELL_SIZE  = 100
RADIUS     = CELL_SIZE // 2 - 6
BOARD_W    = COLS * CELL_SIZE
BOARD_H    = ROWS * CELL_SIZE
SCORE_H    = 50     # thin bar at top showing scores
STATUS_H   = 60     # status message row
HEADER_H   = SCORE_H + STATUS_H
WINDOW_W   = BOARD_W
WINDOW_H   = BOARD_H + HEADER_H

# ── Difficulty → Minimax depth ────────────────────────────────────────────────
DIFFICULTIES = [
    {"label": "Easy",   "depth": 2, "colour": GREEN},
    {"label": "Medium", "depth": 4, "colour": YELLOW},
    {"label": "Hard",   "depth": 6, "colour": RED},
]

# ── Game states ───────────────────────────────────────────────────────────────
STATE_MENU    = "menu"
STATE_PLAYING = "playing"


# ── Sound helpers ─────────────────────────────────────────────────────────────

def _make_tone(freq: float, duration: float, volume: float = 0.4) -> pygame.mixer.Sound:
    """Generates a simple sine-wave tone without any external audio files."""
    sample_rate = 44100
    n = int(sample_rate * duration)
    buf = bytearray(n * 2)                          # 16-bit mono samples
    for i in range(n):
        t = i / sample_rate
        fade = 1.0 - i / n                          # linear fade-out
        val = int(volume * 32767 * fade * math.sin(2 * math.pi * freq * t))
        val = max(-32768, min(32767, val))
        struct.pack_into("<h", buf, i * 2, val)
    return pygame.mixer.Sound(buffer=buf)


def load_sounds():
    """Returns a dict of pre-built Sound objects."""
    return {
        "drop": _make_tone(freq=520, duration=0.08),
        "win":  _make_tone(freq=880, duration=0.5, volume=0.5),
        "lose": _make_tone(freq=220, duration=0.5, volume=0.5),
        "draw": _make_tone(freq=400, duration=0.3, volume=0.3),
    }


# ── Drawing helpers ───────────────────────────────────────────────────────────

def draw_score_bar(surface, scores, font):
    """Top bar: 'Player  N – N  AI'."""
    pygame.draw.rect(surface, (20, 20, 20), (0, 0, WINDOW_W, SCORE_H))

    # Player score (left)
    p_text = font.render(f"Player  {scores[PLAYER]}", True, RED)
    surface.blit(p_text, p_text.get_rect(midleft=(16, SCORE_H // 2)))

    # AI score (right)
    a_text = font.render(f"{scores[AI]}  AI", True, YELLOW)
    surface.blit(a_text, a_text.get_rect(midright=(WINDOW_W - 16, SCORE_H // 2)))

    # Divider line
    pygame.draw.line(surface, LIGHT_GREY, (0, SCORE_H - 1), (WINDOW_W, SCORE_H - 1))


def draw_status(surface, message, colour, font):
    """Row below the score bar."""
    pygame.draw.rect(surface, DARK_GREY, (0, SCORE_H, WINDOW_W, STATUS_H))
    text = font.render(message, True, colour)
    surface.blit(text, text.get_rect(center=(WINDOW_W // 2, SCORE_H + STATUS_H // 2)))


def draw_board(surface, board):
    """Renders the 6×7 grid and all placed pieces."""
    pygame.draw.rect(surface, BLUE, (0, HEADER_H, BOARD_W, BOARD_H))
    for r in range(ROWS):
        for c in range(COLS):
            piece = board[r][c]
            colour = RED if piece == PLAYER else (YELLOW if piece == AI else BLACK)
            cx = c * CELL_SIZE + CELL_SIZE // 2
            cy = HEADER_H + r * CELL_SIZE + CELL_SIZE // 2
            pygame.draw.circle(surface, colour, (cx, cy), RADIUS)


def draw_hover(surface, col):
    """Ghost piece in the header showing where the player's piece will land."""
    cx = col * CELL_SIZE + CELL_SIZE // 2
    cy = SCORE_H + STATUS_H // 2
    pygame.draw.circle(surface, (*RED, 160), (cx, cy), RADIUS)


# ── Menu screen ───────────────────────────────────────────────────────────────

def run_menu(surface, font_title, font_btn):
    """
    Blocking loop that draws the difficulty-selector screen.
    Returns the chosen depth (int) when the user clicks a button.
    """
    btn_w, btn_h = 180, 60
    gap          = 30
    total_w      = len(DIFFICULTIES) * btn_w + (len(DIFFICULTIES) - 1) * gap
    start_x      = (WINDOW_W - total_w) // 2
    btn_y        = WINDOW_H // 2 + 20

    buttons = []
    for i, diff in enumerate(DIFFICULTIES):
        x = start_x + i * (btn_w + gap)
        buttons.append({"rect": pygame.Rect(x, btn_y, btn_w, btn_h), **diff})

    while True:
        mouse_pos = pygame.mouse.get_pos()

        surface.fill(DARK_GREY)

        # Title
        title = font_title.render("CONNECT FOUR", True, WHITE)
        surface.blit(title, title.get_rect(center=(WINDOW_W // 2, WINDOW_H // 2 - 100)))

        # Sub-title
        sub = font_btn.render("Choose difficulty", True, LIGHT_GREY)
        surface.blit(sub, sub.get_rect(center=(WINDOW_W // 2, WINDOW_H // 2 - 40)))

        # Difficulty buttons
        for btn in buttons:
            hovered = btn["rect"].collidepoint(mouse_pos)
            colour  = btn["colour"]
            bg      = tuple(min(255, c + 40) for c in colour) if hovered else (40, 40, 40)
            border  = colour

            pygame.draw.rect(surface, bg, btn["rect"], border_radius=10)
            pygame.draw.rect(surface, border, btn["rect"], width=3, border_radius=10)

            label = font_btn.render(btn["label"], True, WHITE if hovered else LIGHT_GREY)
            surface.blit(label, label.get_rect(center=btn["rect"].center))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                for btn in buttons:
                    if btn["rect"].collidepoint(event.pos):
                        return btn["depth"]


# ── Main game loop ────────────────────────────────────────────────────────────

def run_game(surface, depth, scores, sounds, font_score, font_status):
    """
    Plays one full game. Updates `scores` in-place.
    Returns True to play again, False to quit.
    """
    board       = create_board()
    game_over   = False
    player_turn = True
    hover_col   = COLS // 2

    def redraw(status_msg, status_colour, show_hover=False):
        surface.fill(DARK_GREY)
        draw_score_bar(surface, scores, font_score)
        draw_status(surface, status_msg, status_colour, font_status)
        draw_board(surface, board)
        if show_hover:
            draw_hover(surface, hover_col)
        pygame.display.flip()

    redraw("Your turn — click a column", WHITE, show_hover=True)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEMOTION and not game_over and player_turn:
                hover_col = max(0, min(COLS - 1, event.pos[0] // CELL_SIZE))
                redraw("Your turn — click a column", WHITE, show_hover=True)

            if event.type == pygame.MOUSEBUTTONDOWN and not game_over and player_turn:
                col = max(0, min(COLS - 1, event.pos[0] // CELL_SIZE))
                if is_valid_column(board, col):
                    row = get_next_open_row(board, col)
                    drop_piece(board, row, col, PLAYER)
                    sounds["drop"].play()

                    if check_winner(board, PLAYER):
                        scores[PLAYER] += 1
                        sounds["win"].play()
                        redraw("You win!  R = restart  M = menu", RED)
                        game_over = True
                    elif is_board_full(board):
                        sounds["draw"].play()
                        redraw("Draw!  R = restart  M = menu", LIGHT_GREY)
                        game_over = True
                    else:
                        redraw("AI is thinking...", YELLOW)
                        player_turn = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return True      # restart same difficulty
                if event.key == pygame.K_m:
                    return False     # back to menu

        # AI turn (outside the event loop so the "thinking" message shows first)
        if not player_turn and not game_over:
            pygame.time.wait(350)
            col = get_ai_move(board, depth)
            row = get_next_open_row(board, col)
            drop_piece(board, row, col, AI)
            sounds["drop"].play()

            if check_winner(board, AI):
                scores[AI] += 1
                sounds["lose"].play()
                redraw("AI wins!  R = restart  M = menu", YELLOW)
                game_over = True
            elif is_board_full(board):
                sounds["draw"].play()
                redraw("Draw!  R = restart  M = menu", LIGHT_GREY)
                game_over = True
            else:
                hover_col = max(0, min(COLS - 1, pygame.mouse.get_pos()[0] // CELL_SIZE))
                redraw("Your turn — click a column", WHITE, show_hover=True)

            player_turn = True


# ── Entry point ───────────────────────────────────────────────────────────────

def main():
    pygame.mixer.pre_init(44100, -16, 1, 512)
    pygame.init()

    surface    = pygame.display.set_mode((WINDOW_W, WINDOW_H))
    pygame.display.set_caption("Connect Four — Human vs AI")

    font_title  = pygame.font.SysFont("Arial", 52, bold=True)
    font_btn    = pygame.font.SysFont("Arial", 28, bold=True)
    font_score  = pygame.font.SysFont("Arial", 22, bold=True)
    font_status = pygame.font.SysFont("Arial", 30, bold=True)

    sounds = load_sounds()
    scores = {PLAYER: 0, AI: 0}

    while True:
        depth      = run_menu(surface, font_title, font_btn)
        play_again = True
        while play_again:
            play_again = run_game(surface, depth, scores, sounds, font_score, font_status)


if __name__ == "__main__":
    main()
