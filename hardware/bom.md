# Bill of Materials

## Electronics

| Qty | Part | Spec | ~Cost |
|-----|------|------|-------|
| 1 | Raspberry Pi 4 Model B | 2 GB+ RAM | $45 |
| 1 | Pi Camera Module 3 Wide | 120° FoV, CSI connector | $35 |
| 1 | CSI ribbon cable | 300 mm (camera arm routing) | $3 |
| 8 | Mini push solenoid | 5 V DC, ≤10 mm diameter, 4-5 mm stroke (e.g. ZHO-0420S). Buy 2 spares. | $12 |
| 1 | ULN2803A | DIP-18 Darlington array | $1 |
| 1 | Breadboard or perfboard | Half-size | $2 |
| 1 | 5 V 4 A DC power supply | Barrel jack (powers Pi via USB-C breakout + solenoids) | $8 |
| 1 | Barrel jack breakout | Screw terminal | $1 |
| 1 | USB-C breakout board | For powering Pi from the shared 5 V rail | $2 |
| — | Hookup wire (22 AWG) | Solid-core, assorted colours | $4 |
| 1 | MicroSD card | 16 GB+, for Pi OS | $6 |

## Hardware

| Qty | Part | Spec | ~Cost |
|-----|------|------|-------|
| 4 | M3 × 40 mm hex standoffs | Male-female, stainless or brass | $3 |
| 8 | M3 × 8 mm screws | Pan head or socket cap | $1 |
| 4 | M3 nuts | — | $0.50 |
| 4 | M2.5 × 6 mm screws + nuts | For Pi mounting holes | $1 |
| 6 | Small rubber O-rings | ~4 mm ID — solenoid tip cushions | $1 |
| — | Zip ties or cable clips | For ribbon cable routing | $1 |

## 3D-Printed Parts

All models in `hardware/models/`. Print in PLA or PETG, 0.2 mm layer height, 20% infill.

| Part | File | Print time (est.) |
|------|------|-------------------|
| Base plate (controller cradle) | `base_plate.scad` | 1.5 h |
| Top plate (solenoid mount) | `top_plate.scad` | 1 h |
| Camera arm | `camera_arm.scad` | 1 h |
| Finger caps ×6 | `finger_cap.scad` | 15 min |
| Pi mounting bracket | `pi_mount.scad` | 30 min |

## Total Estimated Cost

~$125 (assuming you already have a 3D printer and soldering tools).
