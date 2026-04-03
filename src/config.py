"""TetrAIs configuration — GPIO pins, NES Tetris geometry, timing constants."""

from __future__ import annotations

from enum import IntEnum
from typing import Dict, List


# ---------------------------------------------------------------------------
# GPIO pin assignments (BCM numbering) — one per NES button / solenoid
# ---------------------------------------------------------------------------

class Button(IntEnum):
    LEFT = 17
    RIGHT = 27
    DOWN = 22
    A = 23      # rotate CW
    B = 24      # rotate CCW
    START = 25


# ---------------------------------------------------------------------------
# NES frame timing (NTSC)
# ---------------------------------------------------------------------------

NES_FPS: float = 60.0988
FRAME_DURATION_S: float = 1.0 / NES_FPS  # ~16.64 ms

MIN_PRESS_FRAMES: int = 1
MIN_RELEASE_FRAMES: int = 1

# Frames-per-row gravity by level (unused in V1, included for reference)
GRAVITY_FRAMES: Dict[int, int] = {
    0: 48, 1: 43, 2: 38, 3: 33, 4: 28,
    5: 23, 6: 18, 7: 13, 8: 8, 9: 6,
    10: 5, 11: 5, 12: 5,
    13: 4, 14: 4, 15: 4,
    16: 3, 17: 3, 18: 3,
}
# Levels 19-28: 2 frames/row.  Level 29+ ("kill screen"): 1 frame/row.


# ---------------------------------------------------------------------------
# NES Tetris screen geometry (256×240 after perspective correction)
# ---------------------------------------------------------------------------

NES_WIDTH: int = 256
NES_HEIGHT: int = 240

PLAYFIELD_X: int = 96   # left pixel edge of the playfield
PLAYFIELD_Y: int = 48   # top pixel edge of the playfield
CELL_SIZE: int = 8       # pixels per cell

BOARD_COLS: int = 10
BOARD_ROWS: int = 20

NEXT_PIECE_X: int = 192  # left edge of next-piece preview box
NEXT_PIECE_Y: int = 112  # top edge of next-piece preview box
NEXT_PIECE_COLS: int = 4
NEXT_PIECE_ROWS: int = 4


# ---------------------------------------------------------------------------
# Piece definitions — Nintendo Rotation System (NRS)
# Each rotation state is a 2-D bitmap (list of rows, each row a list of 0/1).
# ---------------------------------------------------------------------------

PIECE_NAMES: List[str] = ["I", "O", "T", "S", "Z", "J", "L"]

PIECE_SHAPES: Dict[str, List[List[List[int]]]] = {
    "I": [
        [[1, 1, 1, 1]],
        [[1], [1], [1], [1]],
    ],
    "O": [
        [[1, 1], [1, 1]],
    ],
    "T": [
        [[0, 1, 0], [1, 1, 1]],
        [[1, 0], [1, 1], [1, 0]],
        [[1, 1, 1], [0, 1, 0]],
        [[0, 1], [1, 1], [0, 1]],
    ],
    "S": [
        [[0, 1, 1], [1, 1, 0]],
        [[1, 0], [1, 1], [0, 1]],
    ],
    "Z": [
        [[1, 1, 0], [0, 1, 1]],
        [[0, 1], [1, 1], [1, 0]],
    ],
    "J": [
        [[1, 0, 0], [1, 1, 1]],
        [[1, 1], [1, 0], [1, 0]],
        [[1, 1, 1], [0, 0, 1]],
        [[0, 1], [0, 1], [1, 1]],
    ],
    "L": [
        [[0, 0, 1], [1, 1, 1]],
        [[1, 0], [1, 0], [1, 1]],
        [[1, 1, 1], [1, 0, 0]],
        [[1, 1], [0, 1], [0, 1]],
    ],
}

# Column of leftmost cell when a piece spawns (rotation 0, top of board)
SPAWN_COL: Dict[str, int] = {
    "I": 3, "O": 4, "T": 3, "S": 3, "Z": 3, "J": 3, "L": 3,
}
SPAWN_ROW: int = 0


# ---------------------------------------------------------------------------
# Vision thresholds
# ---------------------------------------------------------------------------

CELL_BRIGHTNESS_THRESHOLD: int = 80  # HSV V-channel: above → filled


# ---------------------------------------------------------------------------
# Solver heuristic weights (El-Tetris style)
# ---------------------------------------------------------------------------

WEIGHT_AGGREGATE_HEIGHT: float = -0.510066
WEIGHT_COMPLETE_LINES: float = 0.760666
WEIGHT_HOLES: float = -0.356630
WEIGHT_BUMPINESS: float = -0.184483


# ---------------------------------------------------------------------------
# Camera / capture
# ---------------------------------------------------------------------------

CAPTURE_WIDTH: int = 640
CAPTURE_HEIGHT: int = 480
CALIBRATION_FILE: str = "calibration.json"
