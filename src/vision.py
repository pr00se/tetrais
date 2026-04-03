"""Game-state parser — reads the NES Tetris screen via OpenCV."""

from __future__ import annotations

from dataclasses import dataclass
from typing import FrozenSet, Optional, Set, Tuple

import cv2
import numpy as np

from src.config import (
    BOARD_COLS,
    BOARD_ROWS,
    CELL_BRIGHTNESS_THRESHOLD,
    CELL_SIZE,
    NEXT_PIECE_COLS,
    NEXT_PIECE_ROWS,
    NEXT_PIECE_X,
    NEXT_PIECE_Y,
    PIECE_NAMES,
    PIECE_SHAPES,
    PLAYFIELD_X,
    PLAYFIELD_Y,
)


@dataclass
class GameState:
    board: np.ndarray
    current_piece: Optional[str]
    next_piece: Optional[str]
    game_over: bool


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _cell_center(row: int, col: int) -> Tuple[int, int]:
    """Pixel centre of a playfield cell in the warped NES-resolution image."""
    x = PLAYFIELD_X + col * CELL_SIZE + CELL_SIZE // 2
    y = PLAYFIELD_Y + row * CELL_SIZE + CELL_SIZE // 2
    return x, y


def _is_filled(hsv: np.ndarray, x: int, y: int, radius: int = 2) -> bool:
    """True when the small region around *(x, y)* is bright enough."""
    h, w = hsv.shape[:2]
    y0, y1 = max(0, y - radius), min(h, y + radius + 1)
    x0, x1 = max(0, x - radius), min(w, x + radius + 1)
    return float(np.mean(hsv[y0:y1, x0:x1, 2])) > CELL_BRIGHTNESS_THRESHOLD


def _match_piece_shape(cells: Set[Tuple[int, int]]) -> Optional[str]:
    """Identify a piece type from a normalised set of cell coordinates."""
    if not cells or len(cells) != 4:
        return None

    min_r = min(r for r, _ in cells)
    min_c = min(c for _, c in cells)
    normalised: FrozenSet[Tuple[int, int]] = frozenset(
        (r - min_r, c - min_c) for r, c in cells
    )

    for name in PIECE_NAMES:
        for shape in PIECE_SHAPES[name]:
            shape_fs: FrozenSet[Tuple[int, int]] = frozenset(
                (r, c)
                for r, row in enumerate(shape)
                for c, v in enumerate(row)
                if v
            )
            if normalised == shape_fs:
                return name
    return None


# ---------------------------------------------------------------------------
# Public parsing functions
# ---------------------------------------------------------------------------

def parse_board(frame: np.ndarray) -> np.ndarray:
    """Extract the 20×10 filled/empty board from a warped RGB frame."""
    hsv = cv2.cvtColor(frame, cv2.COLOR_RGB2HSV)
    board = np.zeros((BOARD_ROWS, BOARD_COLS), dtype=np.int8)

    for r in range(BOARD_ROWS):
        for c in range(BOARD_COLS):
            x, y = _cell_center(r, c)
            if _is_filled(hsv, x, y):
                board[r, c] = 1
    return board


def parse_next_piece(frame: np.ndarray) -> Optional[str]:
    """Identify the piece shown in the next-piece preview window."""
    hsv = cv2.cvtColor(frame, cv2.COLOR_RGB2HSV)
    cells: Set[Tuple[int, int]] = set()

    for r in range(NEXT_PIECE_ROWS):
        for c in range(NEXT_PIECE_COLS):
            x = NEXT_PIECE_X + c * CELL_SIZE + CELL_SIZE // 2
            y = NEXT_PIECE_Y + r * CELL_SIZE + CELL_SIZE // 2
            if _is_filled(hsv, x, y):
                cells.add((r, c))

    return _match_piece_shape(cells)


def detect_game_over(board: np.ndarray, prev_board: Optional[np.ndarray]) -> bool:
    """Heuristic: blocks in the top two rows and the board hasn't changed."""
    if not np.any(board[0:2, 3:7]):
        return False
    if prev_board is not None and np.array_equal(board, prev_board):
        return True
    return False


def parse_frame(
    frame: np.ndarray,
    prev_board: Optional[np.ndarray] = None,
) -> GameState:
    """Full-frame parse → ``GameState``."""
    board = parse_board(frame)
    next_piece = parse_next_piece(frame)
    game_over = detect_game_over(board, prev_board)

    current_piece: Optional[str] = None
    if prev_board is not None:
        diff = board.astype(np.int16) - prev_board.astype(np.int16)
        new_cells = set(zip(*np.where(diff > 0)))
        if len(new_cells) == 4:
            current_piece = _match_piece_shape(new_cells)

    if current_piece is None:
        current_piece = next_piece

    return GameState(
        board=board,
        current_piece=current_piece,
        next_piece=next_piece,
        game_over=game_over,
    )
