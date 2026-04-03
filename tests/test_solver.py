"""Tests for the Tetris AI solver."""

from __future__ import annotations

import numpy as np
import pytest

from src.config import BOARD_COLS, BOARD_ROWS, PIECE_SHAPES
from src.solver import (
    Placement,
    drop_row,
    evaluate,
    find_best_placement,
    fits,
    generate_moves,
    place_piece,
    shape_cells,
    shape_dimensions,
    solve,
)


# ------------------------------------------------------------------
# Fixtures
# ------------------------------------------------------------------

@pytest.fixture()
def empty_board() -> np.ndarray:
    return np.zeros((BOARD_ROWS, BOARD_COLS), dtype=np.int8)


@pytest.fixture()
def board_with_gap() -> np.ndarray:
    """Full bottom row with a 4-wide gap at columns 6-9."""
    board = np.zeros((BOARD_ROWS, BOARD_COLS), dtype=np.int8)
    board[19, :6] = 1
    return board


# ------------------------------------------------------------------
# shape_cells / shape_dimensions
# ------------------------------------------------------------------

class TestShapeCells:
    def test_i_horizontal(self) -> None:
        assert shape_cells(PIECE_SHAPES["I"][0]) == [(0, 0), (0, 1), (0, 2), (0, 3)]

    def test_o(self) -> None:
        cells = shape_cells(PIECE_SHAPES["O"][0])
        assert len(cells) == 4
        assert (0, 0) in cells and (1, 1) in cells

    def test_all_pieces_have_four_cells(self) -> None:
        for name, rotations in PIECE_SHAPES.items():
            for idx, shape in enumerate(rotations):
                assert len(shape_cells(shape)) == 4, f"{name} rot {idx}"


class TestShapeDimensions:
    def test_i_horizontal(self) -> None:
        assert shape_dimensions(PIECE_SHAPES["I"][0]) == (1, 4)

    def test_i_vertical(self) -> None:
        assert shape_dimensions(PIECE_SHAPES["I"][1]) == (4, 1)

    def test_o(self) -> None:
        assert shape_dimensions(PIECE_SHAPES["O"][0]) == (2, 2)


# ------------------------------------------------------------------
# fits
# ------------------------------------------------------------------

class TestFits:
    def test_empty_board(self, empty_board: np.ndarray) -> None:
        cells = shape_cells(PIECE_SHAPES["T"][0])
        assert fits(empty_board, cells, 0, 0) is True

    def test_out_of_bounds_right(self, empty_board: np.ndarray) -> None:
        cells = shape_cells(PIECE_SHAPES["I"][0])
        assert fits(empty_board, cells, 0, 8) is False

    def test_out_of_bounds_bottom(self, empty_board: np.ndarray) -> None:
        cells = shape_cells(PIECE_SHAPES["I"][1])
        assert fits(empty_board, cells, 18, 0) is False

    def test_collision(self, empty_board: np.ndarray) -> None:
        empty_board[19, 0] = 1
        cells = shape_cells(PIECE_SHAPES["O"][0])
        assert fits(empty_board, cells, 18, 0) is False


# ------------------------------------------------------------------
# drop_row
# ------------------------------------------------------------------

class TestDropRow:
    def test_empty_board(self, empty_board: np.ndarray) -> None:
        cells = shape_cells(PIECE_SHAPES["O"][0])
        assert drop_row(empty_board, cells, 0) == 18

    def test_i_horizontal_empty(self, empty_board: np.ndarray) -> None:
        cells = shape_cells(PIECE_SHAPES["I"][0])
        assert drop_row(empty_board, cells, 0) == 19

    def test_stacked(self, empty_board: np.ndarray) -> None:
        empty_board[19, :] = 1
        cells = shape_cells(PIECE_SHAPES["I"][0])
        assert drop_row(empty_board, cells, 0) == 18

    def test_no_fit(self) -> None:
        board = np.ones((BOARD_ROWS, BOARD_COLS), dtype=np.int8)
        cells = shape_cells(PIECE_SHAPES["O"][0])
        assert drop_row(board, cells, 0) == -1


# ------------------------------------------------------------------
# place_piece
# ------------------------------------------------------------------

class TestPlacePiece:
    def test_line_clear(self) -> None:
        board = np.zeros((BOARD_ROWS, BOARD_COLS), dtype=np.int8)
        board[19, :6] = 1
        cells = shape_cells(PIECE_SHAPES["I"][0])
        result, lines = place_piece(board, cells, 19, 6)
        assert lines == 1
        assert np.sum(result[19]) == 0

    def test_no_clear(self, empty_board: np.ndarray) -> None:
        cells = shape_cells(PIECE_SHAPES["O"][0])
        result, lines = place_piece(empty_board, cells, 18, 0)
        assert lines == 0
        assert result[18, 0] == 1
        assert result[19, 1] == 1


# ------------------------------------------------------------------
# evaluate
# ------------------------------------------------------------------

class TestEvaluate:
    def test_empty_is_best(self, empty_board: np.ndarray) -> None:
        one_block = empty_board.copy()
        one_block[19, 0] = 1
        assert evaluate(empty_board, 0) > evaluate(one_block, 0)

    def test_holes_penalised(self, empty_board: np.ndarray) -> None:
        no_hole = empty_board.copy()
        no_hole[19, 0] = 1

        with_hole = empty_board.copy()
        with_hole[18, 0] = 1  # block above row 19 → hole at 19,0

        assert evaluate(no_hole, 0) > evaluate(with_hole, 0)

    def test_line_clear_bonus(self, empty_board: np.ndarray) -> None:
        assert evaluate(empty_board, 1) > evaluate(empty_board, 0)


# ------------------------------------------------------------------
# find_best_placement / solve
# ------------------------------------------------------------------

class TestFindBestPlacement:
    def test_finds_placement(self, empty_board: np.ndarray) -> None:
        p = find_best_placement(empty_board, "T")
        assert p is not None
        assert 0 <= p.rotation < len(PIECE_SHAPES["T"])

    def test_all_pieces(self, empty_board: np.ndarray) -> None:
        for piece in PIECE_SHAPES:
            assert find_best_placement(empty_board, piece) is not None, piece


class TestSolve:
    def test_returns_moves(self, empty_board: np.ndarray) -> None:
        moves = solve(empty_board, "T")
        assert moves is not None and len(moves) > 0

    def test_all_pieces(self, empty_board: np.ndarray) -> None:
        for piece in PIECE_SHAPES:
            assert solve(empty_board, piece) is not None, piece
