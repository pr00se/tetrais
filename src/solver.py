"""Tetris AI — heuristic placement search and move generation."""

from __future__ import annotations

from typing import List, NamedTuple, Optional, Tuple

import numpy as np

from src.config import (
    BOARD_COLS,
    BOARD_ROWS,
    PIECE_SHAPES,
    SPAWN_COL,
    SPAWN_ROW,
    WEIGHT_AGGREGATE_HEIGHT,
    WEIGHT_BUMPINESS,
    WEIGHT_COMPLETE_LINES,
    WEIGHT_HOLES,
    Button,
)


# ---------------------------------------------------------------------------
# Data types
# ---------------------------------------------------------------------------

class Placement(NamedTuple):
    rotation: int
    col: int
    score: float


class Move(NamedTuple):
    button: Button
    frames: int


# ---------------------------------------------------------------------------
# Shape helpers
# ---------------------------------------------------------------------------

def shape_cells(shape: List[List[int]]) -> List[Tuple[int, int]]:
    """Return occupied (row, col) offsets for a shape bitmap."""
    return [
        (r, c)
        for r, row in enumerate(shape)
        for c, val in enumerate(row)
        if val
    ]


def shape_dimensions(shape: List[List[int]]) -> Tuple[int, int]:
    """Return (height, width) of a shape bitmap."""
    return len(shape), max(len(row) for row in shape)


# ---------------------------------------------------------------------------
# Board simulation
# ---------------------------------------------------------------------------

def fits(board: np.ndarray, cells: List[Tuple[int, int]], row: int, col: int) -> bool:
    """True when *cells* placed at *(row, col)* are in-bounds and don't overlap."""
    for dr, dc in cells:
        r, c = row + dr, col + dc
        if r < 0 or r >= BOARD_ROWS or c < 0 or c >= BOARD_COLS:
            return False
        if board[r, c]:
            return False
    return True


def drop_row(board: np.ndarray, cells: List[Tuple[int, int]], col: int) -> int:
    """Lowest row where the piece can rest.  Returns -1 if it cannot be placed."""
    row = 0
    if not fits(board, cells, row, col):
        return -1
    while fits(board, cells, row + 1, col):
        row += 1
    return row


def place_piece(
    board: np.ndarray,
    cells: List[Tuple[int, int]],
    row: int,
    col: int,
) -> Tuple[np.ndarray, int]:
    """Place *cells* at *(row, col)*, clear complete lines.

    Returns ``(new_board, lines_cleared)``.
    """
    new_board = board.copy()
    for dr, dc in cells:
        new_board[row + dr, col + dc] = 1

    full_rows = [r for r in range(BOARD_ROWS) if np.all(new_board[r])]
    lines_cleared = len(full_rows)
    if full_rows:
        remaining = np.delete(new_board, full_rows, axis=0)
        empty = np.zeros((lines_cleared, BOARD_COLS), dtype=np.int8)
        new_board = np.vstack([empty, remaining])

    return new_board, lines_cleared


# ---------------------------------------------------------------------------
# Heuristic evaluation
# ---------------------------------------------------------------------------

def evaluate(board: np.ndarray, lines_cleared: int) -> float:
    """Score a post-placement board state."""
    heights = np.zeros(BOARD_COLS, dtype=int)
    for c in range(BOARD_COLS):
        filled = np.nonzero(board[:, c])[0]
        heights[c] = (BOARD_ROWS - filled[0]) if len(filled) else 0

    aggregate_height = int(np.sum(heights))

    holes = 0
    for c in range(BOARD_COLS):
        block_found = False
        for r in range(BOARD_ROWS):
            if board[r, c]:
                block_found = True
            elif block_found:
                holes += 1

    bumpiness = int(np.sum(np.abs(np.diff(heights))))

    return (
        WEIGHT_AGGREGATE_HEIGHT * aggregate_height
        + WEIGHT_COMPLETE_LINES * lines_cleared
        + WEIGHT_HOLES * holes
        + WEIGHT_BUMPINESS * bumpiness
    )


# ---------------------------------------------------------------------------
# Placement search
# ---------------------------------------------------------------------------

def find_best_placement(board: np.ndarray, piece: str) -> Optional[Placement]:
    """Return the best *(rotation, column, score)* for *piece*, or ``None``."""
    rotations = PIECE_SHAPES[piece]
    best: Optional[Placement] = None

    for rot_idx, shape in enumerate(rotations):
        cells = shape_cells(shape)
        _, width = shape_dimensions(shape)

        for col in range(BOARD_COLS - width + 1):
            row = drop_row(board, cells, col)
            if row < 0:
                continue

            new_board, lines = place_piece(board, cells, row, col)
            score = evaluate(new_board, lines)

            if best is None or score > best.score:
                best = Placement(rotation=rot_idx, col=col, score=score)

    return best


# ---------------------------------------------------------------------------
# Move generation
# ---------------------------------------------------------------------------

def generate_moves(
    piece: str,
    target_rotation: int,
    target_col: int,
    drop_distance: int,
) -> List[Move]:
    """Translate a target placement into a timed button-press sequence."""
    moves: List[Move] = []

    num_rotations = len(PIECE_SHAPES[piece])
    if num_rotations > 1 and target_rotation != 0:
        cw = target_rotation
        ccw = num_rotations - target_rotation
        btn, presses = (Button.A, cw) if cw <= ccw else (Button.B, ccw)
        moves.extend(Move(btn, 1) for _ in range(presses))

    # Horizontal taps (approximate — ignores NES rotation-pivot shift)
    delta = target_col - SPAWN_COL[piece]
    if delta < 0:
        moves.extend(Move(Button.LEFT, 1) for _ in range(abs(delta)))
    elif delta > 0:
        moves.extend(Move(Button.RIGHT, 1) for _ in range(delta))

    # Soft drop — hold DOWN long enough for the piece to land
    drop_frames = min(drop_distance * 2 + 4, 60)
    if drop_frames > 0:
        moves.append(Move(Button.DOWN, drop_frames))

    return moves


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def solve(board: np.ndarray, piece: str) -> Optional[List[Move]]:
    """Given a board and piece type, return the button-press sequence or ``None``."""
    placement = find_best_placement(board, piece)
    if placement is None:
        return None

    cells = shape_cells(PIECE_SHAPES[piece][placement.rotation])
    landing_row = drop_row(board, cells, placement.col)
    distance = landing_row - SPAWN_ROW

    return generate_moves(piece, placement.rotation, placement.col, distance)
