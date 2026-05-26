"""Pygame-based Neon Tic Tac Toe GUI.

Features:
- Ultra-neon cyberpunk colour scheme (black background, neon pink X, neon cyan O).
- Ghost-preview hover on empty cells.
- Procedurally generated sound effects (no external WAV files needed).
- In-game mode selection screen (PvP / PvC).
- Animated winning line highlight.
- Game-over overlay with replay button.
- Full Minimax AI via the existing ComputerPlayer class.
"""

import os
import sys
import math
import pygame
import numpy as np

# ---------------------------------------------------------------------------
# Ensure src is importable when running directly
# ---------------------------------------------------------------------------
_BASE = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.abspath(os.path.join(_BASE, ".."))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from tictactoe.board import Board
from tictactoe.player import ComputerPlayer

# ---------------------------------------------------------------------------
# Sound helpers – procedural synthesis (no WAV files needed)
# ---------------------------------------------------------------------------

def _synth(samples_mono: np.ndarray) -> pygame.mixer.Sound | None:
    """Convert a mono float64 waveform (values in -1..1) into a pygame Sound."""
    try:
        pcm = (np.clip(samples_mono, -1, 1) * 32767).astype(np.int16)
        stereo = np.column_stack((pcm, pcm))
        return pygame.sndarray.make_sound(stereo)
    except Exception:
        return None

def _make_click(sr=44100) -> pygame.mixer.Sound | None:
    """Crisp 'tick' for placing a mark."""
    dur = 0.07
    t = np.linspace(0, dur, int(sr * dur), endpoint=False)
    env = np.exp(-t * 45)
    wave = np.sin(2 * np.pi * 1200 * t) * 0.3 + np.sin(2 * np.pi * 600 * t) * 0.2
    return _synth(wave * env)

def _make_hover(sr=44100) -> pygame.mixer.Sound | None:
    """Very soft, subtle tick when hovering over a new cell."""
    dur = 0.03
    t = np.linspace(0, dur, int(sr * dur), endpoint=False)
    env = np.exp(-t * 80)
    wave = np.sin(2 * np.pi * 1800 * t) * 0.12
    return _synth(wave * env)

def _make_win(sr=44100) -> pygame.mixer.Sound | None:
    """Ascending 3-note fanfare for a win."""
    notes = [523.25, 659.25, 783.99]  # C5, E5, G5
    segments = []
    for freq in notes:
        dur = 0.15
        t = np.linspace(0, dur, int(sr * dur), endpoint=False)
        env = np.exp(-t * 8)
        seg = (np.sin(2 * np.pi * freq * t) * 0.35 +
               np.sin(2 * np.pi * freq * 2 * t) * 0.15)  # add octave shimmer
        segments.append(seg * env)
    # Small silence between notes
    gap = np.zeros(int(sr * 0.04))
    wave = np.concatenate([segments[0], gap, segments[1], gap, segments[2]])
    return _synth(wave)

def _make_draw(sr=44100) -> pygame.mixer.Sound | None:
    """Descending wah-wah tone for a draw."""
    dur = 0.4
    t = np.linspace(0, dur, int(sr * dur), endpoint=False)
    freq = 400 - 150 * (t / dur)  # descending pitch
    env = np.exp(-t * 5) * 0.35
    wave = np.sin(2 * np.pi * np.cumsum(freq) / sr) * env
    return _synth(wave)

def _make_invalid(sr=44100) -> pygame.mixer.Sound | None:
    """Short buzz for invalid moves."""
    dur = 0.12
    t = np.linspace(0, dur, int(sr * dur), endpoint=False)
    env = np.exp(-t * 20) * 0.25
    # Square-ish wave at low freq = buzzy
    wave = np.sign(np.sin(2 * np.pi * 150 * t)) * env
    return _synth(wave)

def _make_menu_click(sr=44100) -> pygame.mixer.Sound | None:
    """Bright pop for menu button clicks."""
    dur = 0.06
    t = np.linspace(0, dur, int(sr * dur), endpoint=False)
    env = np.exp(-t * 50)
    wave = np.sin(2 * np.pi * 900 * t) * 0.3
    return _synth(wave * env)


# ---------------------------------------------------------------------------
# Colour palette
# ---------------------------------------------------------------------------
BLACK       = (0, 0, 0)
DARK_CARD   = (12, 12, 18)
GRID_LINE   = (40, 40, 65)
NEON_PINK   = (255, 0, 85)
NEON_CYAN   = (0, 255, 204)
NEON_GREEN  = (0, 255, 120)
WHITE       = (255, 255, 255)
MUTED       = (120, 120, 140)
HOVER_BG    = (22, 22, 35)

# Ghost colours (semi-transparent look via lighter tints)
GHOST_PINK  = (120, 40, 60)
GHOST_CYAN  = (30, 120, 110)

# ---------------------------------------------------------------------------
# Dimensions
# ---------------------------------------------------------------------------
WIN_W, WIN_H = 520, 700
CELL = 140
GRID_LEFT = (WIN_W - 3 * CELL) // 2
GRID_TOP  = 170


# ===================================================================
# Main GUI class
# ===================================================================
class NeonTicTacToe:
    """Full-featured Pygame GUI for Tic-Tac-Toe."""

    # ----- init --------------------------------------------------------
    def __init__(self):
        pygame.init()
        pygame.mixer.init(frequency=44100, channels=2)
        self.screen = pygame.display.set_mode((WIN_W, WIN_H))
        pygame.display.set_caption("NEON TIC TAC TOE")
        self.clock = pygame.time.Clock()

        # Sounds – all procedurally generated, no WAV files needed
        self.snd_click      = _make_click()       # placing X or O
        self.snd_hover      = _make_hover()        # hovering over a new empty cell
        self.snd_win        = _make_win()          # ascending fanfare on win
        self.snd_draw       = _make_draw()         # descending wah on draw
        self.snd_invalid    = _make_invalid()      # buzz on invalid move attempt
        self.snd_menu_click = _make_menu_click()   # menu button pop

        # Fonts
        self.font_title = pygame.font.SysFont("Arial", 40, bold=True)
        self.font_btn   = pygame.font.SysFont("Arial", 26, bold=True)
        self.font_cell  = pygame.font.SysFont("Arial", 72, bold=True)
        self.font_info  = pygame.font.SysFont("Arial", 22, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 18)

        # State
        self.board = Board()
        self.current_turn = "X"
        self.game_active = True
        self.ai_player: ComputerPlayer | None = None
        self.player_names = {"X": "Player 1", "O": "Player 2"}
        self.scores = {"X": 0, "O": 0, "draws": 0}
        self.message = ""
        self.show_overlay = False
        self.hover_idx: int | None = None
        self._prev_hover_idx: int | None = None  # for hover sound triggering
        self.win_cells: list[int] = []

        # Scene control
        self.scene = "menu"  # "menu" or "game"

    # ----- helpers: sound ----------------------------------------------
    def _play(self, snd):
        if snd:
            snd.play()

    # ----- helpers: drawing --------------------------------------------
    def _cell_rect(self, idx: int) -> pygame.Rect:
        row, col = divmod(idx, 3)
        return pygame.Rect(GRID_LEFT + col * CELL, GRID_TOP + row * CELL, CELL, CELL)

    def _idx_from_pos(self, pos) -> int | None:
        x, y = pos
        if not (GRID_LEFT <= x < GRID_LEFT + 3 * CELL and GRID_TOP <= y < GRID_TOP + 3 * CELL):
            return None
        col = (x - GRID_LEFT) // CELL
        row = (y - GRID_TOP) // CELL
        return row * 3 + col

    # ----- drawing: menu scene -----------------------------------------
    def _draw_menu(self):
        self.screen.fill(BLACK)
        # Title
        title = self.font_title.render("NEON TIC TAC TOE", True, NEON_PINK)
        self.screen.blit(title, ((WIN_W - title.get_width()) // 2, 80))

        # Subtitle
        sub = self.font_info.render("Choose Game Mode", True, MUTED)
        self.screen.blit(sub, ((WIN_W - sub.get_width()) // 2, 150))

        # Buttons
        self._btn_pvp = pygame.Rect(WIN_W // 2 - 160, 250, 320, 60)
        self._btn_pvc = pygame.Rect(WIN_W // 2 - 160, 340, 320, 60)
        self._btn_quit = pygame.Rect(WIN_W // 2 - 160, 430, 320, 60)

        for rect, label, colour in [
            (self._btn_pvp,  "Player vs Player", NEON_CYAN),
            (self._btn_pvc,  "Player vs Computer (AI)", NEON_PINK),
            (self._btn_quit, "Quit", MUTED),
        ]:
            pygame.draw.rect(self.screen, colour, rect, 3, border_radius=8)
            txt = self.font_btn.render(label, True, colour)
            self.screen.blit(txt, (rect.centerx - txt.get_width() // 2, rect.centery - txt.get_height() // 2))

    # ----- drawing: game scene -----------------------------------------
    def _draw_game(self):
        self.screen.fill(BLACK)

        # --- Header card ---
        pygame.draw.rect(self.screen, DARK_CARD, (15, 15, WIN_W - 30, 130), border_radius=12)

        # Title
        title = self.font_btn.render("NEON TIC TAC TOE", True, NEON_PINK)
        self.screen.blit(title, ((WIN_W - title.get_width()) // 2, 22))

        # Turn indicator
        turn_color = NEON_PINK if self.current_turn == "X" else NEON_CYAN
        turn_txt = self.font_info.render(
            f"Turn: {self.player_names[self.current_turn]} ({self.current_turn})",
            True, turn_color)
        self.screen.blit(turn_txt, (25, 58))

        # Scores
        sx = self.font_small.render(f"{self.player_names['X']}: {self.scores['X']}", True, NEON_PINK)
        so = self.font_small.render(f"{self.player_names['O']}: {self.scores['O']}", True, NEON_CYAN)
        sd = self.font_small.render(f"Draws: {self.scores['draws']}", True, MUTED)
        self.screen.blit(sx, (25, 95))
        self.screen.blit(so, (200, 95))
        self.screen.blit(sd, (390, 95))

        # --- Grid ---
        for idx in range(9):
            rect = self._cell_rect(idx)
            bg = HOVER_BG if idx == self.hover_idx else DARK_CARD
            pygame.draw.rect(self.screen, bg, rect, border_radius=6)
            pygame.draw.rect(self.screen, GRID_LINE, rect, 2, border_radius=6)

        # --- Marks ---
        for idx, val in enumerate(self.board.grid):
            if val == " ":
                continue
            rect = self._cell_rect(idx)
            inset = rect.inflate(-30, -30)
            if val == "X":
                self._draw_x(inset, ghost=False, win=(idx in self.win_cells))
            else:
                self._draw_o(inset, ghost=False, win=(idx in self.win_cells))

        # --- Ghost preview ---
        if self.game_active and self.hover_idx is not None:
            if self.board.grid[self.hover_idx] == " ":
                inset = self._cell_rect(self.hover_idx).inflate(-30, -30)
                if self.current_turn == "X":
                    self._draw_x(inset, ghost=True)
                else:
                    self._draw_o(inset, ghost=True)

        # --- Bottom bar: Back to menu ---
        back = self.font_small.render("Press  M = Menu  |  R = Replay", True, MUTED)
        self.screen.blit(back, ((WIN_W - back.get_width()) // 2, WIN_H - 35))

    def _draw_x(self, rect: pygame.Rect, ghost=False, win=False):
        colour = NEON_GREEN if win else (GHOST_PINK if ghost else NEON_PINK)
        w = 3 if ghost else 6
        pad = 8
        pygame.draw.line(self.screen, colour,
                         (rect.left + pad, rect.top + pad),
                         (rect.right - pad, rect.bottom - pad), w)
        pygame.draw.line(self.screen, colour,
                         (rect.right - pad, rect.top + pad),
                         (rect.left + pad, rect.bottom - pad), w)

    def _draw_o(self, rect: pygame.Rect, ghost=False, win=False):
        colour = NEON_GREEN if win else (GHOST_CYAN if ghost else NEON_CYAN)
        w = 3 if ghost else 6
        pygame.draw.circle(self.screen, colour, rect.center, rect.width // 2 - 4, w)

    # ----- drawing: overlay --------------------------------------------
    def _draw_overlay(self):
        # Semi-transparent dark overlay
        overlay = pygame.Surface((WIN_W, WIN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 190))
        self.screen.blit(overlay, (0, 0))

        # Result message
        msg = self.font_title.render(self.message, True, NEON_GREEN)
        self.screen.blit(msg, ((WIN_W - msg.get_width()) // 2, WIN_H // 2 - 60))

        # Instruction
        hint = self.font_info.render("R = Replay   |   M = Menu   |   Q = Quit", True, WHITE)
        self.screen.blit(hint, ((WIN_W - hint.get_width()) // 2, WIN_H // 2 + 20))

    # ----- game logic --------------------------------------------------
    def _start_game(self, mode: str):
        """Reset state and switch to game scene."""
        self.board.reset()
        self.current_turn = "X"
        self.game_active = True
        self.show_overlay = False
        self.message = ""
        self.win_cells = []
        self.scores = {"X": 0, "O": 0, "draws": 0}

        if mode == "pvp":
            self.ai_player = None
            self.player_names = {"X": "Player 1", "O": "Player 2"}
        else:
            self.ai_player = ComputerPlayer("NeuralNet AI", "O")
            self.player_names = {"X": "Human", "O": "NeuralNet AI"}

        self.scene = "game"

    def _make_move(self, idx: int):
        """Apply a move for the current player, check outcome."""
        if not self.board.is_valid_move(idx):
            return
        self.board.make_move(idx, self.current_turn)
        self._play(self.snd_click)

        # Check winner
        winner = self.board.check_winner()
        if winner:
            self.game_active = False
            self.scores[winner] += 1
            self._play(self.snd_win)
            self.message = f"{self.player_names[winner]} WINS!"
            self._find_win_cells(winner)
            self.show_overlay = True
            return

        # Check draw
        if self.board.is_full():
            self.game_active = False
            self.scores["draws"] += 1
            self._play(self.snd_draw)
            self.message = "IT'S A DRAW!"
            self.show_overlay = True
            return

        # Switch turn
        self.current_turn = "O" if self.current_turn == "X" else "X"

    def _find_win_cells(self, symbol: str):
        """Populate self.win_cells with the winning line indices."""
        lines = [
            (0, 1, 2), (3, 4, 5), (6, 7, 8),
            (0, 3, 6), (1, 4, 7), (2, 5, 8),
            (0, 4, 8), (2, 4, 6),
        ]
        for a, b, c in lines:
            if self.board.grid[a] == self.board.grid[b] == self.board.grid[c] == symbol:
                self.win_cells = [a, b, c]
                return

    def _ai_move(self):
        """Let the AI make its move."""
        if not self.game_active or self.ai_player is None:
            return
        if self.current_turn != self.ai_player.symbol:
            return
        move = self.ai_player.get_move(self.board)
        self._make_move(move)

    def _reset_round(self):
        """Keep scores, reset board for a new round."""
        self.board.reset()
        self.current_turn = "X"
        self.game_active = True
        self.show_overlay = False
        self.message = ""
        self.win_cells = []

    # ----- main loop ---------------------------------------------------
    def run(self):
        running = True
        ai_timer_set = False

        while running:
            # --- Events ---
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.MOUSEMOTION:
                    if self.scene == "game":
                        new_idx = self._idx_from_pos(event.pos)
                        # Play hover tick only when entering a new empty cell
                        if (new_idx is not None
                                and new_idx != self._prev_hover_idx
                                and self.game_active
                                and self.board.grid[new_idx] == " "):
                            self._play(self.snd_hover)
                        self._prev_hover_idx = new_idx
                        self.hover_idx = new_idx

                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.scene == "menu":
                        if self._btn_pvp.collidepoint(event.pos):
                            self._play(self.snd_menu_click)
                            self._start_game("pvp")
                        elif self._btn_pvc.collidepoint(event.pos):
                            self._play(self.snd_menu_click)
                            self._start_game("pvc")
                        elif self._btn_quit.collidepoint(event.pos):
                            self._play(self.snd_menu_click)
                            running = False

                    elif self.scene == "game" and not self.show_overlay:
                        idx = self._idx_from_pos(event.pos)
                        if idx is not None and self.game_active:
                            # Block clicks during AI turn
                            if self.ai_player and self.current_turn == self.ai_player.symbol:
                                continue
                            # Buzz on invalid (occupied) cell
                            if not self.board.is_valid_move(idx):
                                self._play(self.snd_invalid)
                                continue
                            self._make_move(idx)
                            # Schedule AI response
                            if self.game_active and self.ai_player and self.current_turn == self.ai_player.symbol:
                                pygame.time.set_timer(pygame.USEREVENT + 1, 400, loops=1)
                                ai_timer_set = True

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        running = False
                    elif event.key == pygame.K_m:
                        self.scene = "menu"
                    elif event.key == pygame.K_r and self.scene == "game":
                        self._reset_round()

                elif event.type == pygame.USEREVENT + 1:
                    ai_timer_set = False
                    self._ai_move()

            # --- Render ---
            if self.scene == "menu":
                self._draw_menu()
            else:
                self._draw_game()
                if self.show_overlay:
                    self._draw_overlay()

            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()


# ===================================================================
# Public entry point (called from main.py)
# ===================================================================
def run_pygame_gui():
    app = NeonTicTacToe()
    app.run()


if __name__ == "__main__":
    run_pygame_gui()
