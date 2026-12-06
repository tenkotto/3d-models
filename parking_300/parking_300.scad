// Six-bay toy-car parking lot. All dimensions are millimetres.
// Export part: all / left / right / base / markings / stops.
// Width matches the 300 mm convenience-store slab; six equal bays.
part = "all";

/* [Parking layout] */
bay_count = 6;
store_width = 300;
side_margin = 24;          // 1.536 m at full scale; usable as side circulation
front_margin = 6;
rear_margin = 6;
bay_width = 42;            // 2.688 m at full scale; close to a roomy 2.7 m bay
bay_depth = 78;
aisle_depth = 38;

/* [Printable details] */
base_thickness = 3;
corner_radius = 3;
access_ramp_depth = 18;
access_nose_thickness = 0.2; // one nominal first layer; avoids a fragile zero-thickness edge
line_width = 1.2;
line_height = 0.6;
stop_width = 22;
stop_depth = 4;
stop_height = 3;
stop_rear_offset = 11; // rear boundary to front edge of stop
joiner_length = 12;
joiner_width = 6;
joiner_thickness = 1;
joiner_clearance = 0.2;
joiner_y = [30, 90];

/* [Hidden] */
$fn = 48;
lot_width = 2 * side_margin + bay_count * bay_width;
lot_depth = front_margin + aisle_depth + bay_depth + rear_margin;
bay_front = front_margin + aisle_depth;
bay_back = bay_front + bay_depth;

assert(bay_count == floor(bay_count) && bay_count > 0);
assert(bay_width > stop_width + line_width);
assert(stop_width > 2 && stop_depth > 1.6 && stop_height > 0.4);
assert(lot_width == store_width);
assert(corner_radius > 0 && corner_radius <= min(side_margin,front_margin,rear_margin));
assert(stop_rear_offset > stop_depth + line_width);
assert(bay_depth > stop_rear_offset);
assert(base_thickness > 0 && line_height > 0 && line_width > 0);
assert(access_nose_thickness > 0 && access_nose_thickness < base_thickness);
assert(access_ramp_depth > front_margin && access_ramp_depth < bay_front);
assert(part == "all" || part == "left" || part == "right" || part == "base" || part == "markings" || part == "stops" || part == "joiner");

module joiner_slots() {
    for(y=joiner_y)
        translate([lot_width/2-joiner_length/2-joiner_clearance,
                   y-joiner_width/2-joiner_clearance, .8])
            cube([joiner_length+2*joiner_clearance,
                  joiner_width+2*joiner_clearance, 1.4]);
}

module rounded_footprint() {
    hull()
        for (x = [corner_radius, lot_width - corner_radius])
            for (y = [corner_radius, lot_depth - corner_radius])
                translate([x, y]) circle(r = corner_radius);
}

module access_height_envelope() {
    // The entrance at Y=0 starts at one printable layer, then rises smoothly
    // to the 3 mm base height. The parking bays begin beyond the ramp.
    union() {
        hull() {
            translate([-1, 0, 0])
                cube([lot_width + 2, 0.01, access_nose_thickness]);
            translate([-1, access_ramp_depth - 0.01, 0])
                cube([lot_width + 2, 0.02, base_thickness]);
        }
        translate([-1, access_ramp_depth - 0.01, 0])
            cube([lot_width + 2, lot_depth - access_ramp_depth + 1.02,
                  base_thickness]);
    }
}

module base_solid() {
    intersection() {
        linear_extrude(base_thickness) rounded_footprint();
        access_height_envelope();
    }
}

module base() {
    difference() {
        base_solid();
        joiner_slots();
    }
}

module joiner() { color("#77736F") cube([joiner_length,joiner_width,joiner_thickness]); }

module markings() {
    translate([0, 0, base_thickness]) union() {
        // Seven dividers and one shared rear line; bay entrances stay open.
        for (i = [0 : bay_count])
            translate([side_margin + i * bay_width - line_width / 2,
                       bay_front, 0])
                cube([line_width, bay_depth, line_height]);
        translate([side_margin - line_width / 2, bay_back - line_width / 2, 0])
            cube([bay_count * bay_width + line_width, line_width, line_height]);
    }
}

module wheel_stop() {
    // Sloped sides and ends, flat bottom, no support required.
    hull() {
        cube([stop_width, stop_depth, 0.2]);
        translate([1, 0.8, stop_height - 0.2])
            cube([stop_width - 2, stop_depth - 1.6, 0.2]);
    }
}

module stops() {
    for (i = [0 : bay_count - 1])
        translate([side_margin + (i + 0.5) * bay_width - stop_width / 2,
                   bay_back - stop_rear_offset, base_thickness])
            wheel_stop();
}

module assembly() {
    union() {
        color("#343C46") base();
        color("#F5F3E9") markings();
        color("#F0BC43") stops();
    }
}

// Both print parts start at Z=0 and fit a 180 x 180 mm bed.
// The cut follows the middle divider; join the flat cut faces with adhesive.
module half(side) {
    translate([-side * lot_width / 2, 0, 0])
        intersection() {
            assembly();
            translate([side * lot_width / 2, -1, -1])
                color("#343C46")
                cube([lot_width / 2, lot_depth + 2, base_thickness + stop_height + 2]);
        }
}
if (part == "base") base();
else if (part == "markings") markings();
else if (part == "stops") stops();
else if (part == "joiner") joiner();
else if (part == "left") half(0);
else if (part == "right") half(1);
else assembly();
