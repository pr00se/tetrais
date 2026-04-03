# Wiring Guide

## Overview

```
  +5 V Rail ──────────────────────────────────────┐
       │                                          │
       ├── Solenoid (+) ──┐                       │
       ├── Solenoid (+) ──┤                       │
       ├── Solenoid (+) ──┤  (all positive leads) │
       ├── Solenoid (+) ──┤                       │
       ├── Solenoid (+) ──┤                       │
       └── Solenoid (+) ──┤                       │
                          │                       │
                     ULN2803A                      │
            IN1-6 ← GPIO    OUT1-6 ← Sol(-)       │
            GND ─── GND rail    COM ──────────────┘
                     │
  GND Rail ──────────┘
```

## Pin Mapping

| NES Button | GPIO (BCM) | Pi Physical Pin | ULN2803A Input | ULN2803A Output |
|------------|-----------|-----------------|----------------|-----------------|
| LEFT       | 17        | 11              | IN1 (pin 1)    | OUT1 (pin 18)   |
| RIGHT      | 27        | 13              | IN2 (pin 2)    | OUT2 (pin 17)   |
| DOWN       | 22        | 15              | IN3 (pin 3)    | OUT3 (pin 16)   |
| A (CW)     | 23        | 16              | IN4 (pin 4)    | OUT4 (pin 15)   |
| B (CCW)    | 24        | 18              | IN5 (pin 5)    | OUT5 (pin 14)   |
| START      | 25        | 22              | IN6 (pin 6)    | OUT6 (pin 13)   |

## ULN2803A Pinout (DIP-18)

```
         ┌───── U ─────┐
  IN1  1 │             │ 18  OUT1
  IN2  2 │             │ 17  OUT2
  IN3  3 │             │ 16  OUT3
  IN4  4 │             │ 15  OUT4
  IN5  5 │  ULN2803A   │ 14  OUT5
  IN6  6 │             │ 13  OUT6
  IN7  7 │             │ 12  OUT7
  IN8  8 │             │ 11  OUT8
  GND  9 │             │ 10  COM
         └─────────────┘
```

- **Pins 1-6 (IN):** Connect to Raspberry Pi GPIO via jumper wires.
- **Pins 13-18 (OUT):** Connect to solenoid negative leads.
- **Pin 9 (GND):** Connect to common ground (shared with Pi GND and PSU GND).
- **Pin 10 (COM):** Connect to +5 V. This powers the internal flyback-clamp diodes that protect against back-EMF when solenoids switch off.

## Power

- **5 V 4 A barrel-jack supply** feeds a central +5 V / GND rail on the breadboard.
- Solenoid positive leads all connect to +5 V.
- Pi is powered from the same +5 V rail via a USB-C breakout board (connect 5 V → VBUS, GND → GND).
- Peak draw: ~3 A (Pi ≈ 1 A + up to 3 solenoids simultaneous ≈ 2 A). The 4 A supply provides headroom.

## Grounding

All grounds must be common:

- PSU GND
- ULN2803A pin 9
- Raspberry Pi GND (any GND pin, e.g. physical pin 6)
- Breadboard GND rail

A single shared ground rail on the breadboard handles this.

## Camera Connection

- Pi Camera Module 3 Wide connects to the Pi CSI-2 port via a 22-pin 300 mm FPC ribbon cable.
- Route the cable down the camera arm channel, secure with small zip ties.
- Ensure the cable contacts face the correct direction on both the camera and Pi connectors (blue tab away from contacts).
