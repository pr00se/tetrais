#!/usr/bin/env python3
"""One-time screen calibration — mark four corners of the TV for perspective correction."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np

from src.config import CALIBRATION_FILE, CAPTURE_HEIGHT, CAPTURE_WIDTH, NES_HEIGHT, NES_WIDTH

from typing import List, Tuple

corners: List[List[int]] = []


def _on_click(event: int, x: int, y: int, flags: int, param: object) -> None:
    if event == cv2.EVENT_LBUTTONDOWN and len(corners) < 4:
        corners.append([x, y])
        print(f"  Corner {len(corners)}/4: ({x}, {y})")


def _open_camera() -> Tuple[object, bool]:
    """Return (camera, is_picamera)."""
    try:
        from picamera2 import Picamera2

        cam = Picamera2()
        cfg = cam.create_still_configuration(
            main={"size": (CAPTURE_WIDTH, CAPTURE_HEIGHT), "format": "RGB888"}
        )
        cam.configure(cfg)
        cam.start()
        return cam, True
    except ImportError:
        pass

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("ERROR: No camera found.")
        sys.exit(1)
    return cap, False


def main() -> None:
    print("=== TetrAIs Screen Calibration ===")
    print()
    print("Click the four corners of the NES Tetris screen:")
    print("  1) Top-left   2) Top-right   3) Bottom-right   4) Bottom-left")
    print("Keys: [r] reset  [q] quit")
    print()

    camera, is_picamera = _open_camera()

    # Grab a single reference frame
    if is_picamera:
        frame_rgb = camera.capture_array()  # type: ignore[union-attr]
        frame_bgr = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2BGR)
        camera.stop()  # type: ignore[union-attr]
    else:
        ret, frame_bgr = camera.read()  # type: ignore[union-attr]
        camera.release()  # type: ignore[union-attr]
        if not ret:
            print("ERROR: Failed to capture frame.")
            sys.exit(1)

    window = "TetrAIs Calibration"
    cv2.namedWindow(window)
    cv2.setMouseCallback(window, _on_click)

    while True:
        display = frame_bgr.copy()
        for i, pt in enumerate(corners):
            cv2.circle(display, tuple(pt), 5, (0, 255, 0), -1)
            cv2.putText(
                display, str(i + 1), (pt[0] + 8, pt[1] - 8),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2,
            )
        if len(corners) >= 2:
            for i in range(len(corners) - 1):
                cv2.line(display, tuple(corners[i]), tuple(corners[i + 1]), (0, 255, 0), 1)
            if len(corners) == 4:
                cv2.line(display, tuple(corners[3]), tuple(corners[0]), (0, 255, 0), 1)

        cv2.imshow(window, display)
        key = cv2.waitKey(30) & 0xFF

        if key == ord("r"):
            corners.clear()
            print("  Reset.")
        elif key == ord("q"):
            print("Aborted.")
            cv2.destroyAllWindows()
            sys.exit(0)

        if len(corners) == 4:
            break

    cv2.destroyAllWindows()

    # Compute homography
    src_pts = np.array(corners, dtype=np.float32)
    dst_pts = np.array([
        [0, 0],
        [NES_WIDTH - 1, 0],
        [NES_WIDTH - 1, NES_HEIGHT - 1],
        [0, NES_HEIGHT - 1],
    ], dtype=np.float32)

    H, _ = cv2.findHomography(src_pts, dst_pts)

    cal_data = {
        "corners": corners,
        "homography": H.tolist(),
        "nes_resolution": [NES_WIDTH, NES_HEIGHT],
    }
    out = Path(CALIBRATION_FILE)
    with open(out, "w") as f:
        json.dump(cal_data, f, indent=2)

    print(f"\nCalibration saved to {out}")

    # Quick preview
    warped = cv2.warpPerspective(frame_bgr, H, (NES_WIDTH, NES_HEIGHT))
    cv2.imshow("Warped Preview", warped)
    print("Press any key to close.")
    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
