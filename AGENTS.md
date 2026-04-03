# AGENTS.md — TetrAIs

Context for AI agents working on this repository.

## What This Project Is

TetrAIs is a physical NES Tetris-playing robot. It uses a Raspberry Pi 4 with a camera to watch a TV, runs a heuristic solver, and physically presses buttons on an NES controller via solenoids. The entire rig is a self-contained 3D-printed unit.

## Architecture

```
TV Screen → Pi Camera → capture.py (perspective warp)
  → vision.py (parse board/piece)
  → solver.py (pick placement)
  → controller.py (GPIO → ULN2803A → solenoids → NES controller buttons)
```

The main loop in `src/main.py` runs this pipeline at ~30 fps.

## Module Map

| File | Responsibility |
|------|----------------|
| `src/config.py` | All constants: GPIO pin assignments (BCM), NES screen geometry (256×240 pixel coordinates), piece shape definitions (Nintendo Rotation System), heuristic weights, timing |
| `src/capture.py` | Camera initialisation (picamera2 with OpenCV fallback), loads `calibration.json` homography, returns perspective-corrected RGB frames |
| `src/vision.py` | Parses a warped frame into `GameState`: 20×10 board (numpy int8), current piece, next piece, game-over flag. Uses HSV brightness thresholds. |
| `src/solver.py` | Enumerates all (rotation, column) placements, scores via weighted heuristics (El-Tetris style: height, lines, holes, bumpiness), returns a list of `Move(button, frames)` |
| `src/controller.py` | `SolenoidController` drives GPIO pins via gpiozero `OutputDevice`. Supports `--dry-run` mode (prints moves, no GPIO). |
| `src/main.py` | Entry point. Argparse (`--dry-run`), signal handling, game loop. |
| `calibrate.py` | Standalone OpenCV GUI tool. User clicks 4 screen corners → computes and saves homography to `calibration.json`. |

## Hardware Directory

`hardware/` contains build documentation and parametric 3D models (OpenSCAD). These are **not** runtime code:

- `bom.md` — full bill of materials with part specs
- `assembly.md` — step-by-step physical build instructions
- `wiring.md` — GPIO ↔ ULN2803A ↔ solenoid pin mapping
- `models/*.scad` — 3D-printable parts (base plate, top plate, camera arm, finger caps, Pi mount)

## Key Constraints

- **Target platform**: Raspberry Pi 4, Raspberry Pi OS, Python 3.9+
- **Real-time loop**: ~30 fps capture. Solver runs in <1 ms. Total pipeline target <50 ms.
- **NES Tetris timing**: NTSC frame = 16.64 ms. Button presses are in NES-frame units. DAS (Delayed Auto Shift) = 16 frames initial, 6 frames repeat — the solver uses individual taps instead.
- **GPIO**: 6 pins driving solenoids through ULN2803A. Pins defined in `config.py` `Button` enum (BCM numbering).
- **Camera**: Pi Camera Module 3 Wide (120° FoV, CSI). Falls back to `cv2.VideoCapture(0)` for USB webcams or development.

## Conventions

- Python 3.9+ (no walrus operator in hot paths, no `slots=True` dataclass, no `X | Y` union syntax at runtime)
- Type hints on all public functions
- Board state: `numpy.ndarray` shape `(20, 10)` dtype `int8` — 1 = filled, 0 = empty
- Piece shapes: `List[List[int]]` bitmaps in `config.PIECE_SHAPES`
- Moves: `List[Move]` where `Move = NamedTuple(button: Button, frames: int)`
- Imports use `from src.<module> import ...`

## Testing

```bash
python -m pytest tests/ -v
```

- `test_solver.py` — covers shape parsing, collision, drop, line clears, evaluation, placement search, move generation
- `test_vision.py` — covers cell coordinate mapping, board parsing from synthetic frames, piece shape matching

Tests run on any machine (no Pi, no camera, no GPIO required).

## Calibration

`calibrate.py` writes `calibration.json` (homography matrix + corner points). `capture.py` loads this at startup. Must re-run if camera or TV position changes. The file is not committed (generated per-setup).

## Extending

- **Improve solver**: current weights are El-Tetris defaults. Tune via genetic algorithm or add lookahead (consider next piece).
- **Level-aware timing**: `config.GRAVITY_FRAMES` has the per-level gravity table. The solver currently ignores it — using it would allow smarter soft-drop timing at high levels.
- **NES rotation pivot**: `generate_moves` approximates horizontal delta from spawn column. Exact NES rotation-pivot offsets per piece would improve accuracy.
- **Game-over recovery**: currently presses Start after a 2-second delay. Could detect the curtain animation for faster restart.
