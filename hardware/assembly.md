# Assembly Instructions

## Prerequisites

- All 3D-printed parts (see `bom.md`)
- All electronics and hardware from the BOM
- Soldering iron, solder, wire strippers
- Small Phillips screwdriver

## Step 1 — Print and Verify Fit

1. Print all parts from `hardware/models/`.
2. Dry-fit the NES controller into the base plate pocket. It should sit snugly with ~0.5 mm clearance per side. Sand the pocket walls if too tight.
3. Dry-fit solenoids into the top plate holes. They should slide in with light friction. If loose, wrap a layer of electrical tape around the solenoid barrel.
4. Confirm the Pi mounts to the bracket using M2.5 screws.

## Step 2 — Solder the Driver Board

On a small breadboard or perfboard:

1. Place the ULN2803A chip.
2. Wire **input pins 1-6** to 6× female jumper headers (these connect to Pi GPIO).
3. Wire **output pins 1-6** to 6× 2-pin headers (these connect to solenoid negative leads).
4. Wire **pin 9 (COM)** to the +5 V rail (for the internal flyback clamp diodes).
5. Wire **pin 10 (GND)** to the common ground rail.
6. Bring +5 V and GND from the barrel jack breakout to the board power rails.

See `wiring.md` for the full pin map.

## Step 3 — Assemble the Frame

1. Thread M3 standoffs into the four corner holes of the **base plate** (from below), secure with M3 nuts on top.
2. Place the NES controller in the pocket, cable exiting from the back.
3. Set the **top plate** on the standoffs and secure with M3 screws from above.
4. Attach the **Pi mounting bracket** to the rear edge of the base plate using M3 screws.
5. Mount the Raspberry Pi to the bracket with M2.5 standoffs + screws.
6. Attach the **camera arm** to the rear of the base plate (two M3 screws into the arm flange holes).

## Step 4 — Install Solenoids

1. Press-fit each solenoid into its hole in the top plate, barrel side up, plunger pointing down.
2. For D-pad solenoids (Left, Right, Down): attach a **finger cap** to each plunger. The angled finger bridges the gap between the solenoid position and the actual button.
3. For A, B, Start solenoids: attach a **straight finger cap** (or just an O-ring on the plunger tip).
4. Verify each plunger tip sits ~2 mm above its target button when the solenoid is de-energised.

## Step 5 — Wire Solenoids

For each solenoid:

1. Connect the **positive** (red) lead to the +5 V rail.
2. Connect the **negative** (black) lead to the corresponding ULN2803A output pin.

Use the pin mapping in `wiring.md`.

## Step 6 — Connect the Pi

1. Run jumper wires from Pi GPIO pins to the ULN2803A input headers:
   - GPIO 17 → IN1 (LEFT)
   - GPIO 27 → IN2 (RIGHT)
   - GPIO 22 → IN3 (DOWN)
   - GPIO 23 → IN4 (A)
   - GPIO 24 → IN5 (B)
   - GPIO 25 → IN6 (START)
2. Connect the Pi Camera Module 3 Wide to the Pi's CSI port via the 300 mm ribbon cable.
3. Route the ribbon cable down the camera arm channel and into the Pi.
4. Mount the camera at the top of the arm, angled toward the TV.
5. Power the Pi via USB-C from the shared 5 V rail (using the USB-C breakout) or a separate USB-C supply.

## Step 7 — Software Setup

On the Pi:

```bash
sudo apt update && sudo apt install -y python3-picamera2 python3-gpiozero python3-opencv python3-numpy
git clone <repo-url> ~/tetrais
cd ~/tetrais
```

## Step 8 — Calibrate

1. Position the rig in front of the TV with the NES powered on and Tetris at the menu screen.
2. Run: `python3 calibrate.py`
3. Click the four corners of the Tetris screen (TL, TR, BR, BL).
4. Verify the warped preview looks correct.

## Step 9 — Test

```bash
python3 -m src.main --dry-run
```

This captures frames and prints planned moves without actuating solenoids. Verify that piece detection and move generation look correct.

## Step 10 — Go Live

```bash
python3 -m src.main
```

Start a Tetris game. TetrAIs will begin playing.
