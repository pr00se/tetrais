// TetrAIs — Top Plate (solenoid mount)
// Sits on 40 mm standoffs above the base plate.
// Print: 0.2 mm layers, 20% infill, PLA/PETG
// -------------------------------------------------------------------

plate_w = 160;
plate_d = 90;
plate_h = 5;

// M3 standoff holes — must match base_plate corner positions
m3_hole = 3.4;
inset   = 7.5;

// Solenoid bore diameter — sized for ~10 mm OD barrel + clearance
sol_bore = 11;

// NES controller pocket offset on the base plate
pocket_x = (plate_w - 128) / 2;   // 16
pocket_y = 10;

// Button positions relative to pocket origin (bottom-left of controller)
// Measured from NES controller physical layout
btn = [
    // [name,  pocket_x_offset, pocket_y_offset]
    //  x = from left edge of ctrl,  y = from front edge of ctrl
    [15,  26],  // LEFT   — D-pad
    [29,  26],  // RIGHT  — D-pad
    [22,  19],  // DOWN   — D-pad
    [97,  23],  // A
    [82,  23],  // B
    [59,  19],  // START
];

module top_plate() {
    difference() {
        cube([plate_w, plate_d, plate_h]);

        // Corner standoff holes
        for (x = [inset, plate_w - inset])
            for (y = [inset, plate_d - inset])
                translate([x, y, -0.1])
                    cylinder(h = plate_h + 0.2, d = m3_hole, $fn = 24);

        // Solenoid bores — one per button
        for (b = btn) {
            sx = pocket_x + b[0];
            sy = pocket_y + b[1];
            translate([sx, sy, -0.1])
                cylinder(h = plate_h + 0.2, d = sol_bore, $fn = 32);
        }
    }
}

top_plate();
