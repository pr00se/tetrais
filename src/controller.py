"""GPIO solenoid driver — physically presses NES controller buttons."""

from __future__ import annotations

import time
from typing import TYPE_CHECKING, Dict, List

from src.config import Button, FRAME_DURATION_S, MIN_RELEASE_FRAMES

if TYPE_CHECKING:
    from gpiozero import OutputDevice


class SolenoidController:
    """Controls push-solenoids via Raspberry Pi GPIO through a ULN2803A."""

    def __init__(self, dry_run: bool = False) -> None:
        self.dry_run = dry_run
        self._devices: Dict[Button, OutputDevice] = {}

        if not dry_run:
            try:
                from gpiozero import OutputDevice as OD

                for button in Button:
                    self._devices[button] = OD(button.value)
            except ImportError:
                raise RuntimeError(
                    "gpiozero is not installed — run with --dry-run on non-Pi systems"
                )

    def press(self, button: Button, frames: int = 1) -> None:
        """Energise a solenoid for *frames* NES frames, then release."""
        duration = frames * FRAME_DURATION_S

        if self.dry_run:
            print(f"  [DRY] {button.name:<6s} {frames}f ({duration * 1000:.1f} ms)")
            time.sleep(duration)
            return

        device = self._devices.get(button)
        if device is None:
            return
        device.on()
        time.sleep(duration)
        device.off()

    def release_all(self) -> None:
        for device in self._devices.values():
            device.off()

    def execute_moves(self, moves: List) -> None:
        """Run a sequence of ``Move(button, frames)`` with inter-press gaps."""
        gap = MIN_RELEASE_FRAMES * FRAME_DURATION_S
        for i, move in enumerate(moves):
            self.press(move.button, move.frames)
            if i < len(moves) - 1:
                time.sleep(gap)

    def cleanup(self) -> None:
        self.release_all()
        for device in self._devices.values():
            device.close()
        self._devices.clear()
