// TetrAIs — Camera Arm
// Vertical post with camera platform at top, mounting flange at bottom.
// Attaches to the rear of the base plate.
// Print: 0.2 mm layers, 30% infill for stiffness, PLA/PETG
// -------------------------------------------------------------------

arm_height   = 250;
arm_width    = 20;
arm_depth    = 12;

// Mounting flange at base
flange_w     = 50;
flange_d     = 20;
flange_h     = 5;
m3_hole      = 3.4;
flange_hole_spacing = 30;  // must match base_plate arm_hole_spacing

// Camera platform at top
cam_plat_w   = 30;
cam_plat_d   = 30;
cam_plat_h   = 4;

// Pi Camera Module 3 mounting holes (12.5 mm × 21 mm pattern, M2)
cam_hole_d   = 2.4;
cam_hole_x   = 12.5;
cam_hole_y   = 21;

// Cable channel (groove down back face of arm)
channel_w    = 16;  // fits 15 mm FPC ribbon cable
channel_depth = 3;

module camera_arm() {
    // Flange
    difference() {
        translate([-(flange_w - arm_width)/2, 0, 0])
            cube([flange_w, flange_d, flange_h]);

        for (dx = [-flange_hole_spacing/2, flange_hole_spacing/2])
            translate([arm_width/2 + dx, flange_d/2, -0.1])
                cylinder(h = flange_h + 0.2, d = m3_hole, $fn = 24);
    }

    // Vertical arm
    difference() {
        translate([0, 0, flange_h])
            cube([arm_width, arm_depth, arm_height]);

        // Cable channel on rear face
        translate([(arm_width - channel_w)/2, arm_depth - channel_depth, flange_h - 0.1])
            cube([channel_w, channel_depth + 0.1, arm_height + 0.2]);
    }

    // Camera platform — angled slightly forward (10°)
    translate([-(cam_plat_w - arm_width)/2, 0, flange_h + arm_height])
        rotate([-10, 0, 0])
            difference() {
                cube([cam_plat_w, cam_plat_d, cam_plat_h]);

                // Camera M2 mounting holes
                cx = cam_plat_w / 2;
                cy = cam_plat_d / 2;
                for (dx = [-cam_hole_x/2, cam_hole_x/2])
                    for (dy = [-cam_hole_y/2, cam_hole_y/2])
                        translate([cx + dx, cy + dy, -0.1])
                            cylinder(h = cam_plat_h + 0.2, d = cam_hole_d, $fn = 20);
            }
}

camera_arm();
