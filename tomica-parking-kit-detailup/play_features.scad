// Child-play feature pack for the 1/64 Tomica parking kit.
// Larger, robust parts; the gate is a print-in-place captured mechanism.

$fn = 48;
part = "play_plate";

font_name = "sans:style=Bold";

module rounded_rect_2d(size=[10,10], r=1) {
    offset(r=r) offset(delta=-r) square(size);
}

module raised_text(txt, size=4, h=0.6) {
    linear_extrude(h)
        text(txt, size=size, font=font_name,
             halign="center", valign="center", spacing=0.95);
}

module barrier_fixed() {
    pivot = [10,16];
    union() {
        linear_extrude(0.8) rounded_rect_2d([14,24],1.5);
        translate([pivot[0],pivot[1],0])
            rotate([0,0,125])
                rotate_extrude(angle=200, $fn=72)
                    translate([4.5,0]) square([2.0,4.6]);

        // Front retainer: 0.5 mm clearance above the moving hub.
        translate([pivot[0],pivot[1],3.8]) cylinder(h=0.8,d=9.4);

        // Realistic control-box face details.
        translate([2.0,2.0,0.8]) cube([8.0,8.0,0.7]);
        translate([4.0,5.8,1.5]) cylinder(h=0.5,d=2.2);
        translate([2.4,10.5,0.8]) cube([7.2,1.0,0.6]);
    }
}

module barrier_arm(angle=0) {
    pivot = [10,16];
    translate([pivot[0],pivot[1],1.3])
        rotate([0,0,angle])
        difference() {
            linear_extrude(2.0)
                union() {
                    circle(d=8.0);
                    translate([0,-1.9]) square([52,3.8]);
                    translate([52,0]) circle(d=4.6);
                }
            // Shallow diagonal recesses act as a painting guide.
            for (x=[10:10:48])
                translate([x,-5,1.45]) rotate([0,0,35]) cube([3.2,10,0.7]);
        }
}

// Captured print-in-place lifting barrier.
// Print flat. After printing, gently free the arm and glue the back plate to
// the side of an existing gantry post. The arm moves roughly 100 degrees.
module barrier_gate() {
    barrier_fixed();
    barrier_arm();
}

module barrier_gate_pair() {
    barrier_gate();
    translate([0,29,0]) barrier_gate();
}

// Large red/green signal housings. Paint the upper lens red and lower green.
module ramp_signal_one() {
    union() {
        linear_extrude(2.8) rounded_rect_2d([12,27],1.4);
        translate([6,19.5,2.8]) cylinder(h=0.8,d=7.2);
        translate([6,8.0,2.8]) cylinder(h=0.8,d=7.2);
        translate([1.5,24.5,2.8]) cube([9,1.2,0.8]);
    }
}

module ramp_signal_pair() {
    ramp_signal_one();
    translate([17,0,0]) ramp_signal_one();
}

// Solid-core attendant/payment booth; slicer infill keeps it light and tough.
module attendant_booth() {
    difference() {
        union() {
            translate([1,1,0]) cube([24,20,29]);
            cube([26,22,2]);
            translate([0,0,29]) cube([26,22,2.4]);
            translate([4,0,24]) cube([18,1.8,5]);
            translate([13,0,26.5]) raised_text("P",4.2,0.8);
        }

        // Front service window and door recesses.
        translate([3.5,-0.1,13]) cube([12,1.2,9.5]);
        translate([17.5,-0.1,3]) cube([6,1.2,19.5]);
        translate([21.5,-0.2,12]) cylinder(h=1.5,d=1.4);

        // Side window recesses.
        translate([0.8,5.0,13]) cube([1.3,11,9.5]);
        translate([23.9,5.0,13]) cube([1.3,11,9.5]);
    }
}

// Tactile but low-profile speed bumps for the 48 mm vehicle lane.
module speed_bump_one() {
    difference() {
        hull() {
            translate([0,4,0]) cube([48,0.1,0.2]);
            translate([0,3.2,0]) cube([48,1.6,1.6]);
        }
        for (x=[4:8:44])
            translate([x,-1,1.05]) rotate([0,0,35]) cube([2.0,10,0.8]);
    }
}

module speed_bump_pair() {
    speed_bump_one();
    translate([0,11,0]) speed_bump_one();
}

// One bed-ready plate. Components stay separate after slicing.
module play_plate() {
    barrier_gate_pair();
    translate([72,0,0]) ramp_signal_pair();
    translate([72,35,0]) speed_bump_pair();
    translate([126,0,0]) attendant_booth();
}

if (part == "barrier_gate") barrier_gate();
else if (part == "barrier_gate_pair") barrier_gate_pair();
else if (part == "ramp_signal_pair") ramp_signal_pair();
else if (part == "attendant_booth") attendant_booth();
else if (part == "speed_bump_pair") speed_bump_pair();
else play_plate();
