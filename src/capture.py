"""Camera capture with perspective correction for reading the NES screen."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import cv2
import numpy as np

from src.config import (
    CALIBRATION_FILE,
    CAPTURE_HEIGHT,
    CAPTURE_WIDTH,
    NES_HEIGHT,
    NES_WIDTH,
)


class CameraCapture:
    """Grabs frames from the Pi Camera and warps them to NES resolution."""

    def __init__(self, calibration_path: str = CALIBRATION_FILE) -> None:
        self._camera: object = None
        self._homography: Optional[np.ndarray] = None
        self._dst_size = (NES_WIDTH, NES_HEIGHT)
        self._use_picamera = False

        self._load_calibration(calibration_path)
        self._init_camera()

    # ------------------------------------------------------------------
    # Setup
    # ------------------------------------------------------------------

    def _load_calibration(self, path: str) -> None:
        cal = Path(path)
        if not cal.exists():
            raise FileNotFoundError(
                f"Calibration file not found: {path}. Run calibrate.py first."
            )
        with open(cal) as f:
            data = json.load(f)
        self._homography = np.array(data["homography"], dtype=np.float64)

    def _init_camera(self) -> None:
        try:
            from picamera2 import Picamera2

            cam = Picamera2()
            cfg = cam.create_still_configuration(
                main={"size": (CAPTURE_WIDTH, CAPTURE_HEIGHT), "format": "RGB888"}
            )
            cam.configure(cfg)
            cam.start()
            self._camera = cam
            self._use_picamera = True
            return
        except ImportError:
            pass

        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            raise RuntimeError("No camera available")
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAPTURE_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAPTURE_HEIGHT)
        self._camera = cap

    # ------------------------------------------------------------------
    # Capture
    # ------------------------------------------------------------------

    def grab_raw(self) -> np.ndarray:
        """Return an un-warped RGB frame."""
        if self._use_picamera:
            return self._camera.capture_array()  # type: ignore[union-attr]

        ret, frame = self._camera.read()  # type: ignore[union-attr]
        if not ret:
            raise RuntimeError("Failed to capture frame")
        return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    def grab(self) -> np.ndarray:
        """Return a perspective-corrected RGB frame at NES resolution."""
        raw = self.grab_raw()
        if self._homography is None:
            return cv2.resize(raw, self._dst_size)
        return cv2.warpPerspective(raw, self._homography, self._dst_size)

    # ------------------------------------------------------------------
    # Teardown
    # ------------------------------------------------------------------

    def close(self) -> None:
        if self._use_picamera:
            self._camera.stop()  # type: ignore[union-attr]
        else:
            self._camera.release()  # type: ignore[union-attr]
