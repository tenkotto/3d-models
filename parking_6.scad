// Six-bay toy-car parking lot. All dimensions are millimetres.
// Export part: "all", "base", "markings", "stops".
part = "all";

/* [Parking layout] */
bay_count = 6;
bay_width = 34;
bay_depth = 78;
aisle_depth = 38;
edge_margin = 6;

/* [Printable details] */
base_thickness = 3;
corner_radius = 3;
line_width = 1.2;
line_height = 0.6;
stop_width = 22;
stop_depth = 4;
stop_height = 3;
stop_rear_offset = 11; // rear boundary to front edge of stop

/* [Hidden] */
$fn = 48;
lot_width = 2 * edge_margin + bay_count * bay_width;
lot_depth = 2 * edge_margin + aisle_depth + bay_depth;
bay_front = edge_margin + aisle_depth;
bay_back = bay_front + bay_depth;

assert(bay_count == floor(bay_count) && bay_count > 0);
assert(bay_width > stop_width + line_width);
assert(stop_width > 2 && stop_depth > 1.6 && stop_height > 0.4);
assert(corner_radius > 0 && corner_radius <= edge_margin);
assert(stop_rear_offset > stop_depth + line_width);
assert(bay_depth > stop_rear_offset);
assert(base_thickness > 0 && line_height > 0 && line_width > 0);
assert(part == "all" || part == "base" || part == "markings" || part == "stops");

module base() {
    linear_extrude(base_thickness)
        hull()
            for (x = [corner_radius, lot_width - corner_radius])
                for (y = [corner_radius, lot_depth - corner_radius])
                    translate([x, y]) circle(r = corner_radius);
}

module markings() {
    translate([0, 0, base_thickness]) union() {
        // Seven dividers and one shared rear line; bay entrances stay open.
        for (i = [0 : bay_count])
            translate([edge_margin + i * bay_width - line_width / 2,
                       bay_front, 0])
                cube([line_width, bay_depth, line_height]);
        translate([edge_margin - line_width / 2, bay_back - line_width / 2, 0])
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
        translate([edge_margin + (i + 0.5) * bay_width - stop_width / 2,
                   bay_back - stop_rear_offset, base_thickness])
            wheel_stop();
}

if (part == "base") base();
else if (part == "markings") markings();
else if (part == "stops") stops();
else union() {
    color("#343C46") base();
    color("#F5F3E9") markings();
    color("#F0BC43") stops();
}
