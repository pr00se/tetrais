// TetrAIs — Base Plate (controller cradle)
// Print: 0.2 mm layers, 20% infill, PLA/PETG
// -------------------------------------------------------------------

// Overall plate
base_w     = 160;
base_d     = 90;
base_h     = 5;

// NES controller pocket (controller is ~125.4 × 52.6 × 18 mm)
ctrl_w     = 128;   // +2.6 mm clearance
ctrl_d     = 54;    // +1.4 mm clearance
pocket_depth = 3;
pocket_x   = (base_w - ctrl_w) / 2;
pocket_y   = 10;    // offset from front edge — cable exits rear

// Standoff mounts (M3)
m3_hole    = 3.4;
inset      = 7.5;   // from plate edges

// Retaining walls — short walls along pocket long edges
wall_h     = 14;    // tall enough to grip controller sides
wall_t     = 2;
wall_len   = 20;

// Camera arm mounting holes on rear edge
arm_hole_spacing = 30;
arm_hole_y       = base_d - 5;

// Pi bracket mounting holes on rear edge
pi_hole_spacing  = 58;  // matches Pi 4 hole width
pi_hole_y        = base_d - 5;

module base_plate() {
    difference() {
        cube([base_w, base_d, base_h]);

        // Controller pocket
        translate([pocket_x, pocket_y, base_h - pocket_depth])
            cube([ctrl_w, ctrl_d, pocket_depth + 0.1]);

        // M3 standoff holes — four corners
        for (x = [inset, base_w - inset])
            for (y = [inset, base_d - inset])
                translate([x, y, -0.1])
                    cylinder(h = base_h + 0.2, d = m3_hole, $fn = 24);

        // Camera arm mounting holes (2×, centered rear)
        for (dx = [-arm_hole_spacing/2, arm_hole_spacing/2])
            translate([base_w/2 + dx, arm_hole_y, -0.1])
                cylinder(h = base_h + 0.2, d = m3_hole, $fn = 24);

        // Pi bracket mounting holes (2×, offset right-rear)
        for (dx = [-pi_hole_spacing/2, pi_hole_spacing/2])
            translate([base_w/2 + dx, pi_hole_y, -0.1])
                cylinder(h = base_h + 0.2, d = m3_hole, $fn = 24);
    }

    // Retaining walls — two per long side of the pocket
    for (side = [0, 1]) {
        x = (side == 0) ? pocket_x - wall_t : pocket_x + ctrl_w;
        for (y_off = [pocket_y + 10, pocket_y + ctrl_d - 10 - wall_len]) {
            translate([x, y_off, base_h])
                cube([wall_t, wall_len, wall_h]);
        }
    }
}

base_plate();
