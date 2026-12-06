// 1/64 model inspired by Seven-Eleven Misato Kamihikona (official 2024 photo).
// Photo-based interpretation, not a surveyed replica. Dimensions in mm.
// Datum: front-left corner of the sidewalk slab, bottom at Z=0; front is -Y.
part = "assembly";
print_orientation = false;
interactive = false;       // true = removable cap locators + working entrance doors
door_open = 0;             // 0 = closed, 1 = fully open
base_width = 300;          // model footprint, intentionally wider than parking
base_depth = 202;
base_thickness = 3;        // matches the existing parking slab
sidewalk_height = 2;
building_x = 6;
building_y = 22;
building_width = 288;      // nominal full-size equivalent: 18.432 m
building_depth = 174;      // nominal full-size equivalent: 11.136 m
wall_thickness = 2.4;
roof_seat_z = 63;
roof_thickness = 2;
parapet_height = 2;
roof_overhang = 2;
frame_width = 1.2;
window_bottom = 6.2;
window_top = 49;
transom_z = 35;
fascia_height = 14;
fascia_relief = 0.6;
brick_panel_width = 28;
brick_course = 2.4;
brick_length = 7.2;
mortar_width = 0.4;
mortar_depth = 0.35;
door_left = 140;
door_width = 36;
door_leaf_width = door_width/2;
door_leaf_bottom = 7.05;
door_leaf_top = 34.55;
door_leaf_thickness = 0.6;
door_clear_sheet = 0.2;
door_plane_y = 23.25;
door_track_left = door_left-door_leaf_width;
door_track_right = door_left+door_width+door_leaf_width;
door_track_front = 22.8;
door_track_back = 24.5;
door_track_clearance = 0.25;
glass_thickness = 0.5;    // STL alternative; clear film can be used instead
glass_clearance = 0.2;   // edge clearance against frame openings
rail_diameter = 1.8;
rail_span = 24;
rail_y = 7;
rail_top = 18;
rail_bottom = 3.2;
rail_radius = 2.2;
socket_clearance = 0.2;  // radial, untested physically
rail_starts = [42,80,116,190,228,266];
split_x = base_width/2;
eps = 0.02;
$fn = 32;

floor_z = base_thickness + sidewalk_height;
right_x = building_x + building_width;
back_y = building_y + building_depth;
front_y = building_y - 2;
glass_y = building_y + 0.5;
roof_top = roof_seat_z + roof_thickness + parapet_height;
window_left = building_x + brick_panel_width;
frame_positions = [34,60.5,87,113.5,140,158,176,203,230,257,292.8];

assert(building_width > door_width && building_depth > 40);
assert(base_width == 300 && base_depth == 202, "Update split/preview checks if changing the footprint.");
assert(roof_thickness >= 1.6 && wall_thickness >= 1.6);
assert(socket_clearance > 0 && glass_clearance > 0);
assert(door_open >= 0 && door_open <= 1);
echo(model_mm=[base_width,base_depth,roof_top], scale=64,
     note="Photo-based dimensions; clearances and physical printing are untested.");

module box(x,y,z,w,d,h) { translate([x,y,z]) cube([w,d,h]); }
module half(which) {
    intersection() {
        children();
        translate([which == "left" ? -1 : split_x,-5,-5])
            cube([which == "left" ? split_x+1 : base_width+5,base_depth+10,150]);
    }
}

module shell() {
    color("#D9D5C9") difference() {
        union() {
            box(0,0,0,base_width,base_depth,base_thickness);
            box(0,0,base_thickness-eps,base_width,24,sidewalk_height+eps);
            box(building_x,building_y,base_thickness-eps,building_width,building_depth,sidewalk_height+eps);
            box(building_x,front_y+wall_thickness,floor_z-eps,wall_thickness,back_y-front_y-wall_thickness,roof_seat_z-floor_z+eps);
            box(building_x,back_y-wall_thickness,floor_z-eps,building_width,wall_thickness,roof_seat_z-floor_z+eps);
            // Glass corner return occupies the first 28 mm of the right wall.
            box(right_x-wall_thickness,50,floor_z-eps,wall_thickness,back_y-50,roof_seat_z-floor_z+eps);
        }
        // Pavement joints: shallow, stopped short of edges and rail sockets.
        for (x=[12:12:base_width-1]) box(x-.15,.4,floor_z-.25,.3,19.2,.3);
        for (y=[10,20]) box(.4,y-.15,floor_z-.25,base_width-.8,.3,.3);
        for (x=rail_starts) for (dx=[0,rail_span])
            translate([x+dx,rail_y,base_thickness])
                cylinder(h=sidewalk_height+.1,d=rail_diameter+2*socket_clearance);
        // Restrained panel joints on unseen sides are a modelling assumption.
        for (y=[62:20:back_y-3]) box(right_x-mortar_depth,y,7,mortar_depth+.1,.4,54);
        for (y=[42:20:back_y-3]) box(building_x-.1,y,7,mortar_depth+.1,.4,54);
        for (x=[24:24:right_x-3]) box(x,back_y-mortar_depth,7,.4,mortar_depth+.1,54);
    }
}

module brick_panel() {
    color("#B48460") difference() {
        box(building_x,front_y,floor_z,brick_panel_width,wall_thickness,window_top-floor_z+eps);
        for (row=[0:ceil((window_top-floor_z)/brick_course)]) {
            z = floor_z + row*brick_course;
            box(building_x-eps,front_y-eps,z,brick_panel_width+2*eps,mortar_depth+eps,mortar_width);
            for (x=[building_x-brick_length+(row%2)*brick_length/2:brick_length:window_left])
                box(x,front_y-eps,z,mortar_width,mortar_depth+eps,brick_course);
        }
    }
}

// Sketch coordinates are X/Z; positive extrusion goes toward the viewer (-Y).
module on_front(x,y,z,depth) {
    translate([x,y,z]) rotate([90,0,0]) linear_extrude(depth) children();
}

module logo(x,y,z,size=17) {
    color("#FAF8EF") box(x,y-1.0,z,size,1.0,size);
    color("#ED7727") on_front(x,y-1.0,z,.4) scale(size/17)
        polygon([[2.7,14.7],[14.4,14.7],[11.4,11.2],[2.7,11.2]]);
    color("#D92D30") on_front(x,y-1.0,z,.4) scale(size/17)
        polygon([[11.4,11.2],[14.4,14.7],[10.4,3.1],[6.9,3.1]]);
    color("#087750") on_front(x+size/2,y-.98,z+size*.22,.5)
        text("ELEVEN",size=size*.17,font="Liberation Sans:style=Bold",halign="center");
}

module facade() {
    union() {
        brick_panel();
        color("#F2EFE2") box(building_x,front_y,window_top,building_width,wall_thickness,fascia_height);
        color("#626B69") {
            box(window_left,front_y,floor_z,right_x-window_left,wall_thickness,window_bottom-floor_z);
            box(window_left,front_y,window_top-frame_width,right_x-window_left,wall_thickness,frame_width+eps);
            box(window_left,front_y,transom_z,right_x-window_left,wall_thickness,frame_width);
            for (x=frame_positions)
                if (!interactive || x != door_left+door_width/2)
                    box(x,front_y,window_bottom-eps,frame_width,wall_thickness,window_top-window_bottom+2*eps);
            if (!interactive) {
                // Fixed-door details used by the original display-only version.
                box(door_left,front_y,7,door_width,wall_thickness,1);
                box(door_left,front_y,20,door_width,wall_thickness,frame_width);
                for (x=[door_left+15,door_left+20]) box(x,front_y-.6,19,1,.7,6);
            }
        }
        // The reference order, from top down, is orange / green / red.
        color("#ED7727") box(building_x,front_y-fascia_relief,60,building_width,fascia_relief+eps,1.5);
        color("#087750") box(building_x,front_y-fascia_relief,55,building_width,fascia_relief+eps,3.2);
        color("#CE2635") box(building_x,front_y-fascia_relief,51,building_width,fascia_relief+eps,1.6);
        logo(128,front_y-fascia_relief,48,15);
    }
}

module side_return() {
    union() {
        color("#F2EFE2") box(right_x-wall_thickness,front_y+wall_thickness,window_top,wall_thickness,30-wall_thickness,fascia_height);
        color("#626B69") {
            for (y=[22.4,48.8]) box(right_x-wall_thickness,y,floor_z,wall_thickness,frame_width,window_top-floor_z+eps);
            for (z=[floor_z,transom_z,window_top-frame_width])
                box(right_x-wall_thickness,22.4,z,wall_thickness,27.6,frame_width);
        }
        color("#ED7727") box(right_x,front_y,60,fascia_relief,30,1.5);
        color("#087750") box(right_x,front_y,55,fascia_relief,30,3.2);
        color("#CE2635") box(right_x,front_y,51,fascia_relief,30,1.6);
    }
}

module roof() {
    color("#494443") union() {
        box(building_x-roof_overhang,building_y-4,roof_seat_z,
            building_width+2*roof_overhang,building_depth+6,roof_thickness);
        difference() {
            box(building_x-roof_overhang,building_y-4,roof_seat_z+roof_thickness-eps,
                building_width+2*roof_overhang,building_depth+6,parapet_height+eps);
            box(building_x-roof_overhang+1.6,building_y-4+1.6,roof_seat_z+roof_thickness-.1,
                building_width+2*roof_overhang-3.2,building_depth+6-3.2,parapet_height+.2);
        }
        for (x=[20:16:right_x-4]) box(x,24,roof_seat_z+roof_thickness-eps,.45,back_y-27,.25+eps);
    }
}

// Eight flat strips are glued to the roof underside. Their outside faces sit
// 0.35 mm inside the wall faces, turning the loose roof into a lift-off cap.
module roof_locator(id="all") {
    color("#494443") {
        if (id=="R1" || id=="all") box(8.75,22.75,61.8,141.25,5,1.2);
        if (id=="R2" || id=="all") box(150,22.75,61.8,141.25,5,1.2);
        if (id=="R3" || id=="all") box(8.75,188.25,61.8,141.25,5,1.2);
        if (id=="R4" || id=="all") box(150,188.25,61.8,141.25,5,1.2);
        if (id=="R5" || id=="all") box(8.75,27.75,61.8,5,80.25,1.2);
        if (id=="R6" || id=="all") box(8.75,108,61.8,5,80.25,1.2);
        if (id=="R7" || id=="all") box(286.25,27.75,61.8,5,80.25,1.2);
        if (id=="R8" || id=="all") box(286.25,108,61.8,5,80.25,1.2);
    }
}
module roof_cap() { roof(); roof_locator(); }

module glass_front() {
    color("#B3CED0") {
        if (!interactive)
            box(window_left+frame_width+glass_clearance,glass_y,window_bottom+glass_clearance,
                right_x-wall_thickness-glass_clearance-(window_left+frame_width+glass_clearance),glass_thickness,
                window_top-window_bottom-frame_width-2*glass_clearance);
        else {
            box(window_left+frame_width+glass_clearance,glass_y,window_bottom+glass_clearance,
                door_left-glass_clearance-(window_left+frame_width+glass_clearance),glass_thickness,
                window_top-window_bottom-frame_width-2*glass_clearance);
            box(door_left+door_width+glass_clearance,glass_y,window_bottom+glass_clearance,
                right_x-wall_thickness-glass_clearance-(door_left+door_width+glass_clearance),glass_thickness,
                window_top-window_bottom-frame_width-2*glass_clearance);
        }
    }
}
module glass_side() {
    color("#B3CED0") box(right_x-wall_thickness-glass_thickness-.1,23.4,window_bottom+.2,
        glass_thickness,25.6,41.2);
}
module glazing_details() {
    color("#F4F4E8") {
        if (!interactive) box(35.4,glass_y-.12,24.2,256.0,.14,1.4);
        else {
            box(35.4,glass_y-.12,24.2,door_left-35.4,.14,1.4);
            box(door_left+door_width,glass_y-.12,24.2,291.4-door_left-door_width,.14,1.4);
        }
    }
    for (x=[39:10:290]) {
        if (!interactive || x < door_left || x > door_left+door_width) {
            color("#ED7727") box(x,glass_y-.16,25.05,1.3,.06,.25);
            color("#087750") box(x,glass_y-.16,24.55,1.3,.06,.3);
        }
    }
    color("#F9F5E8") box(183,glass_y-.2,28,16,.24,5);
    color("#C62936") on_front(184,glass_y-.18,29,.2)
        text("たばこ",size=2.8,font="Hiragino Sans:style=W6");
    color("#087750") on_front(194,glass_y-.18,29,.2)
        text("酒",size=2.8,font="Hiragino Sans:style=W6");
}

module door_track_lower() {
    color("#626B69") union() {
        box(door_track_left-.5,door_track_front,6.25,
            door_track_right-door_track_left+1,door_track_back-door_track_front,.6);
        box(door_track_left-.5,door_track_front,6.85,
            door_track_right-door_track_left+1,.2,1.0);
        box(door_track_left-.5,door_track_back-.2,6.85,
            door_track_right-door_track_left+1,.2,1.0);
        box(door_track_left-.5,door_track_front,6.85,.5,
            door_track_back-door_track_front,1.0);
        box(door_track_right,door_track_front,6.85,.5,
            door_track_back-door_track_front,1.0);
    }
}
module door_track_upper() {
    color("#626B69") union() {
        box(door_track_left-.5,door_track_front,34.75,
            door_track_right-door_track_left+1,door_track_back-door_track_front,.6);
        box(door_track_left-.5,door_track_front,33.75,
            door_track_right-door_track_left+1,.2,1.0);
        box(door_track_left-.5,door_track_back-.2,33.75,
            door_track_right-door_track_left+1,.2,1.0);
    }
}
module door_leaf_frame(x=0,handle_right=true) {
    h=door_leaf_top-door_leaf_bottom;
    color("#626B69") translate([x,door_plane_y,door_leaf_bottom]) union() {
        cube([door_leaf_width,door_leaf_thickness,1.2]);
        translate([0,0,h-1.2]) cube([door_leaf_width,door_leaf_thickness,1.2]);
        cube([1.2,door_leaf_thickness,h]);
        translate([door_leaf_width-1.2,0,0]) cube([1.2,door_leaf_thickness,h]);
        translate([0,0,12.5]) cube([door_leaf_width,door_leaf_thickness,1.0]);
        // Automatic sliding leaves omit protruding handles so they can pass
        // behind the adjacent fixed glazing without interference.
    }
}
module door_leaf_glass(x=0) {
    color("#B3CED0")
        box(x+1.2,door_plane_y+door_leaf_thickness,door_leaf_bottom+1.2,
            door_leaf_width-2.4,door_clear_sheet,door_leaf_top-door_leaf_bottom-2.4);
}
module door_leaf(x=0,with_glass=true,handle_right=true) {
    door_leaf_frame(x,handle_right);
    if (with_glass) door_leaf_glass(x);
}
module door_leaves(open=door_open,with_glass=true) {
    door_leaf(door_left-door_leaf_width*open,with_glass,true);
    door_leaf(door_left+door_leaf_width+door_leaf_width*open,with_glass,false);
}
module door_system(open=door_open,with_glass=true) {
    door_track_lower(); door_track_upper(); door_leaves(open,with_glass);
}

module rod(a,b,d) {
    hull() { translate(a) sphere(d=d); translate(b) sphere(d=d); }
}
module rail_raw(x) {
    color("#A9ADAA") {
        for (dx=[0,rail_span])
            translate([x+dx,rail_y,rail_bottom]) cylinder(h=rail_top-rail_radius-rail_bottom,d=rail_diameter);
        rod([x+rail_radius,rail_y,rail_top],[x+rail_span-rail_radius,rail_y,rail_top],rail_diameter);
        for (i=[0:5]) {
            a=i*15; b=(i+1)*15;
            rod([x+rail_radius-rail_radius*cos(a),rail_y,rail_top-rail_radius+rail_radius*sin(a)],
                [x+rail_radius-rail_radius*cos(b),rail_y,rail_top-rail_radius+rail_radius*sin(b)],rail_diameter);
            rod([x+rail_span-rail_radius+rail_radius*cos(a),rail_y,rail_top-rail_radius+rail_radius*sin(a)],
                [x+rail_span-rail_radius+rail_radius*cos(b),rail_y,rail_top-rail_radius+rail_radius*sin(b)],rail_diameter);
        }
    }
}
module rail_at(x) {
    intersection() {
        rail_raw(x);
        box(x-2,rail_y-2,0,rail_span+4,2.65,rail_top+2);
    }
}
module rails() { for (x=rail_starts) rail_at(x); }
module mat() { color("#3F4D4B") box(142,13,floor_z,32,6,.5); }

module assembly() {
    shell(); facade(); side_return();
    if (interactive) roof_cap(); else roof();
    glass_front(); glass_side(); glazing_details(); rails(); mat();
    if (interactive) door_system(door_open,true);
}
module selected() {
    if (part == "shell_left") half("left") shell();
    else if (part == "shell_right") half("right") shell();
    else if (part == "facade_left") half("left") facade();
    else if (part == "facade_right") half("right") facade();
    else if (part == "roof_left") half("left") roof();
    else if (part == "roof_right") half("right") roof();
    else if (part == "side_return") side_return();
    else if (part == "glass_left") half("left") glass_front();
    else if (part == "glass_right") half("right") glass_front();
    else if (part == "glass_side") glass_side();
    else if (part == "rail") rail_at(0);
    else if (part == "mat") mat();
    else if (part == "assembly") assembly();
    else assert(false,"Unknown part");
}

if (print_orientation && (part == "facade_left" || part == "facade_right" || part == "glass_left" || part == "glass_right" || part == "rail"))
    rotate([-90,0,0]) selected();
else if (print_orientation && (part == "side_return" || part == "glass_side"))
    rotate([0,-90,0]) selected();
else selected();
