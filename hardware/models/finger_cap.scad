// TetrAIs — Finger Cap (solenoid plunger extension)
// Press-fits onto a solenoid plunger and extends to press the NES button.
//
// Two variants:
//   offset = 0  → straight cap (for A, B, Start — solenoid directly above button)
//   offset > 0  → angled cap  (for D-pad — solenoid center is offset from button)
//
// Print: 0.16 mm layers, 100% infill, PLA
// -------------------------------------------------------------------

// Solenoid plunger socket
plunger_od     = 4;     // outer diameter of typical mini solenoid plunger
socket_id      = plunger_od + 0.3;  // friction fit
socket_depth   = 5;
socket_wall    = 1.5;

// Extension stem
stem_len       = 10;    // vertical distance from socket bottom to button tip
stem_d         = 5;

// Button contact pad
pad_d          = 4;
pad_h          = 1.5;
oring_groove_d = 3;     // recess for a small O-ring cushion
oring_groove_h = 0.8;

// Horizontal offset for D-pad variant (0 for straight caps)
offset         = 0;     // change to ~4 for D-pad angled caps

module finger_cap() {
    // Socket (top — receives solenoid plunger)
    translate([0, 0, stem_len + pad_h])
        difference() {
            cylinder(h = socket_depth, d = socket_id + socket_wall * 2, $fn = 24);
            translate([0, 0, -0.1])
                cylinder(h = socket_depth + 0.2, d = socket_id, $fn = 24);
        }

    // Stem — straight or angled
    if (offset == 0) {
        translate([0, 0, pad_h])
            cylinder(h = stem_len, d = stem_d, $fn = 24);
    } else {
        hull() {
            translate([0, 0, stem_len + pad_h - 0.1])
                cylinder(h = 0.1, d = stem_d, $fn = 24);
            translate([offset, 0, pad_h])
                cylinder(h = 0.1, d = stem_d, $fn = 24);
        }
    }

    // Button contact pad (bottom)
    translate([offset, 0, 0])
        difference() {
            cylinder(h = pad_h, d = pad_d, $fn = 24);
            // O-ring groove on contact face
            translate([0, 0, -0.1])
                cylinder(h = oring_groove_h + 0.1, d = oring_groove_d, $fn = 24);
        }
}

finger_cap();

// To generate the D-pad angled variant, uncomment and set offset:
// translate([20, 0, 0]) { offset = 4; finger_cap(); }
