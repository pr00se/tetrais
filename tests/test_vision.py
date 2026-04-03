"""Tests for the vision / game-state parser."""

from __future__ import annotations

import numpy as np
import pytest

from src.config import (
    BOARD_COLS,
    BOARD_ROWS,
    CELL_SIZE,
    NES_HEIGHT,
    NES_WIDTH,
    PLAYFIELD_X,
    PLAYFIELD_Y,
)
from src.vision import _cell_center, _match_piece_shape, parse_board


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def _blank_frame() -> np.ndarray:
    """All-black NES-resolution RGB frame → every cell reads as empty."""
    return np.zeros((NES_HEIGHT, NES_WIDTH, 3), dtype=np.uint8)


def _fill_cell(frame: np.ndarray, row: int, col: int, color: tuple = (255, 255, 255)) -> None:
    """Paint a single board cell white (or *color*) so it reads as filled."""
    x, y = _cell_center(row, col)
    r = CELL_SIZE // 2
    frame[y - r : y + r + 1, x - r : x + r + 1] = color


# ------------------------------------------------------------------
# _cell_center
# ------------------------------------------------------------------

class TestCellCenter:
    def test_origin(self) -> None:
        x, y = _cell_center(0, 0)
        assert x == PLAYFIELD_X + CELL_SIZE // 2
        assert y == PLAYFIELD_Y + CELL_SIZE // 2

    def test_bottom_right(self) -> None:
        x, y = _cell_center(BOARD_ROWS - 1, BOARD_COLS - 1)
        assert x == PLAYFIELD_X + (BOARD_COLS - 1) * CELL_SIZE + CELL_SIZE // 2
        assert y == PLAYFIELD_Y + (BOARD_ROWS - 1) * CELL_SIZE + CELL_SIZE // 2


# ------------------------------------------------------------------
# parse_board
# ------------------------------------------------------------------

class TestParseBoard:
    def test_empty_frame(self) -> None:
        board = parse_board(_blank_frame())
        assert board.shape == (BOARD_ROWS, BOARD_COLS)
        assert np.sum(board) == 0

    def test_single_cell(self) -> None:
        frame = _blank_frame()
        _fill_cell(frame, 19, 0)
        board = parse_board(frame)
        assert board[19, 0] == 1
        assert np.sum(board) == 1

    def test_full_bottom_row(self) -> None:
        frame = _blank_frame()
        for c in range(BOARD_COLS):
            _fill_cell(frame, 19, c)
        board = parse_board(frame)
        assert np.all(board[19] == 1)
        assert np.sum(board) == BOARD_COLS


# ------------------------------------------------------------------
# _match_piece_shape
# ------------------------------------------------------------------

class TestMatchPieceShape:
    def test_i_horizontal(self) -> None:
        assert _match_piece_shape({(0, 0), (0, 1), (0, 2), (0, 3)}) == "I"

    def test_o(self) -> None:
        assert _match_piece_shape({(0, 0), (0, 1), (1, 0), (1, 1)}) == "O"

    def test_t(self) -> None:
        assert _match_piece_shape({(0, 1), (1, 0), (1, 1), (1, 2)}) == "T"

    def test_empty(self) -> None:
        assert _match_piece_shape(set()) is None

    def test_offset_normalised(self) -> None:
        assert _match_piece_shape({(5, 3), (5, 4), (5, 5), (5, 6)}) == "I"

    def test_three_cells_returns_none(self) -> None:
        assert _match_piece_shape({(0, 0), (0, 1), (0, 2)}) is None
