// TetrAIs — Raspberry Pi 4 Mounting Bracket
// L-shaped bracket: vertical flange screws to base plate rear edge,
// horizontal shelf holds the Pi with M2.5 standoffs.
// Print: 0.2 mm layers, 30% infill, PLA/PETG
// -------------------------------------------------------------------

// Pi 4 Model B dimensions
pi_w           = 85.6;
pi_d           = 56.5;
pi_hole_d      = 2.7;     // M2.5 clearance
pi_hole_inset_x = 3.5;    // from board edge to hole centre
pi_hole_inset_y = 3.5;
pi_hole_dx     = 58;      // x distance between mounting holes
pi_hole_dy     = 49;      // y distance between mounting holes

// Bracket dimensions
shelf_w        = pi_w + 10;   // 5 mm margin each side
shelf_d        = pi_d + 10;
shelf_h        = 3;

flange_w       = shelf_w;
flange_h       = 25;
flange_t       = 4;

// Base plate attachment holes — must match base_plate pi_hole_spacing
m3_hole        = 3.4;
base_hole_spacing = 58;

// Standoff pillars under the Pi
standoff_h     = 6;
standoff_od    = 5;

module pi_mount() {
    // Vertical flange
    difference() {
        cube([flange_w, flange_t, flange_h]);

        // Two M3 holes for attaching to base plate rear edge
        for (dx = [-base_hole_spacing/2, base_hole_spacing/2])
            translate([flange_w/2 + dx, -0.1, flange_h/2])
                rotate([-90, 0, 0])
                    cylinder(h = flange_t + 0.2, d = m3_hole, $fn = 24);
    }

    // Horizontal shelf
    translate([0, flange_t, 0])
        difference() {
            cube([shelf_w, shelf_d, shelf_h]);

            // Pi M2.5 mounting holes (4×)
            pi_ox = (shelf_w - pi_w) / 2 + pi_hole_inset_x;
            pi_oy = (shelf_d - pi_d) / 2 + pi_hole_inset_y;
            for (dx = [0, pi_hole_dx])
                for (dy = [0, pi_hole_dy])
                    translate([pi_ox + dx, pi_oy + dy, -0.1])
                        cylinder(h = shelf_h + 0.2, d = pi_hole_d, $fn = 20);
        }

    // Standoff pillars (lift Pi off shelf for airflow)
    pi_ox = (shelf_w - pi_w) / 2 + pi_hole_inset_x;
    pi_oy = (shelf_d - pi_d) / 2 + pi_hole_inset_y;
    for (dx = [0, pi_hole_dx])
        for (dy = [0, pi_hole_dy])
            translate([pi_ox + dx, flange_t + pi_oy + dy, shelf_h])
                difference() {
                    cylinder(h = standoff_h, d = standoff_od, $fn = 24);
                    translate([0, 0, -0.1])
                        cylinder(h = standoff_h + 0.2, d = pi_hole_d, $fn = 20);
                }
}

pi_mount();
