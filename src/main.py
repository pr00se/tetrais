#!/usr/bin/env python3
"""TetrAIs main loop — capture → parse → solve → execute."""

from __future__ import annotations

import argparse
import signal
import sys
import time

from typing import Optional

import numpy as np

from src.capture import CameraCapture
from src.config import BOARD_COLS, BOARD_ROWS, Button
from src.controller import SolenoidController
from src.solver import solve
from src.vision import parse_frame

TARGET_FPS = 30
FRAME_BUDGET = 1.0 / TARGET_FPS


class TetrAIs:
    def __init__(self, dry_run: bool = False) -> None:
        self.dry_run = dry_run
        self.camera = CameraCapture()
        self.controller = SolenoidController(dry_run=dry_run)
        self.prev_board: Optional[np.ndarray] = None
        self.prev_piece: Optional[str] = None
        self.running = False

    # ------------------------------------------------------------------

    def _on_signal(self, sig: int, frame: object) -> None:
        print("\nShutting down…")
        self.running = False

    def run(self) -> None:
        signal.signal(signal.SIGINT, self._on_signal)
        signal.signal(signal.SIGTERM, self._on_signal)

        mode = "DRY RUN" if self.dry_run else "LIVE"
        print(f"TetrAIs starting ({mode}).  Ctrl-C to stop.")

        self.running = True
        empty = np.zeros((BOARD_ROWS, BOARD_COLS), dtype=np.int8)

        while self.running:
            t0 = time.monotonic()

            try:
                frame = self.camera.grab()
            except RuntimeError as exc:
                print(f"capture error: {exc}")
                time.sleep(0.1)
                continue

            state = parse_frame(frame, self.prev_board)

            if state.game_over:
                print("Game over — pressing START to restart.")
                time.sleep(2.0)
                self.controller.press(Button.START, 3)
                time.sleep(1.0)
                self.prev_board = None
                self.prev_piece = None
                continue

            if state.current_piece and state.current_piece != self.prev_piece:
                locked = self.prev_board if self.prev_board is not None else empty
                moves = solve(locked, state.current_piece)
                if moves:
                    if self.dry_run:
                        print(f"piece={state.current_piece}  moves:")
                    self.controller.execute_moves(moves)
                self.prev_piece = state.current_piece

            self.prev_board = state.board

            elapsed = time.monotonic() - t0
            remaining = FRAME_BUDGET - elapsed
            if remaining > 0:
                time.sleep(remaining)

        self.shutdown()

    def shutdown(self) -> None:
        self.controller.cleanup()
        self.camera.close()
        print("TetrAIs stopped.")


def main() -> None:
    parser = argparse.ArgumentParser(description="TetrAIs — NES Tetris AI Player")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run without GPIO (prints moves to console)",
    )
    args = parser.parse_args()
    TetrAIs(dry_run=args.dry_run).run()


if __name__ == "__main__":
    main()
