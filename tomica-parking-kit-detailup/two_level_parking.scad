// Tomica 1/64 Two-Level Parking Garage -- finished-concept version
// 16 bays per floor, scale-audited 94 mm aisle, open concrete frame,
// side circulation lanes and a support-free rear ramp.

use <play_features.scad>

$fn = 36;
part = "assembly";

body_w = 462;
main_d = 258;
total_d = 319;
side_lane = 91;
ramp_outer_w = 61;
ramp_curb_w = 3;
ramp_road_w = ramp_outer_w-2*ramp_curb_w;
ramp_x0 = 40;
ramp_length = 382;
ramp_x1 = 422;
ramp_y0 = 258;
ramp_transition = 70;
ramp_rise = 53;

base_t = 3;
clear_h = 50;
deck_t = 3;
deck_z = base_t + clear_h;
road_z = deck_z + deck_t;
column_size = 8;
original_column_x = [91,171,251,331];

// Retrofit support kit: the already-printed base and deck stay unchanged.
// Two freestanding posts support the east tiles; twelve U-clips grip existing
// 3 mm walls.  Optional 0.4 mm caps compensate for real printer tolerances.
ground_wall_t = 3;
ground_wall_h = 16;
retrofit_floor_x = 371;
retrofit_wall_x = [131,211,291,371];
retrofit_side_y = [41,217];
retrofit_floor_outer = 10;
retrofit_floor_h = clear_h-0.4;
retrofit_clip_outer = 8;
retrofit_clip_slot = 3.4;
retrofit_clip_depth = 5.2;
retrofit_clip_h = retrofit_clip_depth
                   +(deck_z-(base_t+ground_wall_h))-0.4;
retrofit_cap_t = 0.4;

stall_depth = 82;
aisle_y0 = stall_depth;
aisle_y1 = aisle_y0+94;
rear_stall_y0 = aisle_y1;
rear_stall_y1 = main_d;
entry_y0 = aisle_y0;
entry_y1 = aisle_y1;
entry_pad_y1 = entry_y1+28;
entry_lane_w = (entry_y1-entry_y0)/2;

// A 3 x 2 split keeps every structural floor tile comfortably inside a
// nominal 220 x 220 mm bed even after adding the 4 mm dovetail tags.
tab_d = 4;
tab_w = 24;
tab_neck = 16;
tab_clear = 0.3;
split_x1 = 154;
split_x2 = 308;
split_y = 159;
entry_x0 = -80;
ramp_mid_x = 231;
ramp_half = 191;
ramp_join_d = 4;
ramp_join_w = 12;
ramp_join_neck = 8;
entry_tag_d = 8;
entry_tag_w = 20;
entry_tag_neck = 14;
ramp_tag_y1 = ramp_y0+16;
ramp_tag_y2 = ramp_y0+45;

// ---------- markings and frame ----------

module direction_arrow(x,y,z,angle=0) {
    translate([x,y,z]) rotate([0,0,angle])
        linear_extrude(0.4)
            polygon([[-12,-2],[2,-2],[2,-6],[12,0],[2,6],[2,2],[-12,2]]);
}

module wheel_stop(x,y,z) {
    translate([x-12,y-1.5,z]) cube([24,3,1.2]);
}

// Flush dovetail tags are inserted vertically.  The wider head prevents the
// assembled pieces from pulling apart horizontally; lifting releases them.
module dovetail_2d(depth,width,neck) {
    polygon([[0,-neck/2], [depth,-width/2],
             [depth,width/2], [0,neck/2]]);
}

module dovetail_tag_x(x,y,z,depth,width,neck,t,dir=1) {
    translate([x,y,z]) scale([dir,1,1])
        linear_extrude(height=t)
            dovetail_2d(depth,width,neck);
}

module dovetail_slot_x(x,y,z,depth,width,neck,t,dir=1) {
    translate([x,y,z]) scale([dir,1,1])
        linear_extrude(height=t)
            offset(delta=tab_clear)
                dovetail_2d(depth,width,neck);
}

module dovetail_tag_y(x,y,z,depth,width,neck,t) {
    translate([x,y,z]) rotate([0,0,90])
        linear_extrude(height=t)
            dovetail_2d(depth,width,neck);
}

module dovetail_slot_y(x,y,z,depth,width,neck,t) {
    translate([x,y,z]) rotate([0,0,90])
        linear_extrude(height=t)
            offset(delta=tab_clear)
                dovetail_2d(depth,width,neck);
}

module parking_layout(z) {
    // Front row: nine 40 x 82 mm perpendicular spaces.
    for (x=[51:40:411])
        translate([x-0.4,4,z]) cube([0.8,74,0.4]);
    for (x=[71:40:391]) wheel_stop(x,10,z);

    // Rear row: seven spaces between dedicated side circulation lanes.
    for (x=[91:40:371])
        translate([x-0.4,rear_stall_y0+4,z]) cube([0.8,74,0.4]);
    for (x=[111:40:351]) wheel_stop(x,main_d-10,z);

    // Center line in the separate 94 mm two-way aisle.
    for (x=[16:48:448])
        translate([x,(aisle_y0+aisle_y1)/2-0.4,z]) cube([26,0.8,0.4]);

    // Lower half enters eastbound; upper half exits westbound.
    direction_arrow(126,105,z,0);
    direction_arrow(306,105,z,0);
    direction_arrow(306,153,z,180);
    direction_arrow(126,153,z,180);
    direction_arrow(410,217,z,90);
    direction_arrow(52,217,z,270);
}

module column_at(x,y,size=column_size) {
    translate([x-size/2,y-size/2,base_t])
        cube([size,size,clear_h]);
    translate([x-2.5,y-2.5,deck_z]) cube([5,5,1.2]);
}

module columns() {
    // Original eight keyed columns.  Keeping these unchanged makes this
    // revision compatible with bases and decks that are already printed.
    for (x=original_column_x) {
        column_at(x,aisle_y0);
        column_at(x,aisle_y1);
    }
}

module column_key_holes() {
    for (x=original_column_x) for (y=[aisle_y0,aisle_y1])
        translate([x-2.8,y-2.8,-0.1]) cube([5.6,5.6,deck_t+0.2]);
}

module retrofit_floor_column() {
    // Wide feet spread load without entering a 32 mm Tomica envelope.
    union() {
        translate([-retrofit_floor_outer/2,-retrofit_floor_outer/2,0])
            cube([retrofit_floor_outer,retrofit_floor_outer,1.2]);
        translate([-column_size/2,-column_size/2,1.2])
            cube([column_size,column_size,retrofit_floor_h-2.4]);
        translate([-retrofit_floor_outer/2,-retrofit_floor_outer/2,
                   retrofit_floor_h-1.2])
            cube([retrofit_floor_outer,retrofit_floor_outer,1.2]);
    }
}

module retrofit_wall_column() {
    // The open-bottom U-channel clips over an existing 3 mm wall.  The
    // 3.4 mm slot provides 0.2 mm clearance per side for PETG.
    difference() {
        translate([-retrofit_clip_outer/2,-retrofit_clip_outer/2,0])
            cube([retrofit_clip_outer,retrofit_clip_outer,retrofit_clip_h]);
        translate([-retrofit_clip_slot/2,-retrofit_clip_outer/2-0.1,-0.1])
            cube([retrofit_clip_slot,retrofit_clip_outer+0.2,
                  retrofit_clip_depth+0.2]);
    }
}

module retrofit_cap(size) {
    translate([-size/2,-size/2,0]) cube([size,size,retrofit_cap_t]);
}

module retrofit_column_kit() {
    // 2 floor posts, 12 wall clips and optional 0.4 mm tolerance caps.
    for (x=[6,22]) translate([x,6,0]) retrofit_floor_column();
    for (i=[0:11])
        translate([42+(i%6)*14,5+floor(i/6)*14,0])
            retrofit_wall_column();
    for (i=[0:1])
        translate([6+i*16,68,0]) retrofit_cap(retrofit_floor_outer);
    for (i=[0:11])
        translate([42+(i%6)*14,61+floor(i/6)*12,0])
            retrofit_cap(retrofit_clip_outer);
}

module installed_retrofit_columns(include_caps=true) {
    // Freestanding pair at the east parking/aisle boundaries.
    for (y=[aisle_y0,aisle_y1]) {
        translate([retrofit_floor_x,y,base_t]) retrofit_floor_column();
        if (include_caps)
            translate([retrofit_floor_x,y,base_t+retrofit_floor_h])
                retrofit_cap(retrofit_floor_outer);
    }

    // Front and rear walls run east-west, so rotate the U-channel 90 degrees.
    for (x=retrofit_wall_x) for (y=[ground_wall_t/2,main_d-ground_wall_t/2]) {
        translate([x,y,base_t+ground_wall_h-retrofit_clip_depth])
            rotate([0,0,90]) retrofit_wall_column();
        if (include_caps)
            translate([x,y,base_t+ground_wall_h-retrofit_clip_depth
                        +retrofit_clip_h]) retrofit_cap(retrofit_clip_outer);
    }

    // West and east wall clips keep the side circulation lanes open.
    for (x=[ground_wall_t/2,body_w-ground_wall_t/2])
        for (y=retrofit_side_y) {
            translate([x,y,base_t+ground_wall_h-retrofit_clip_depth])
                retrofit_wall_column();
            if (include_caps)
                translate([x,y,base_t+ground_wall_h-retrofit_clip_depth
                            +retrofit_clip_h]) retrofit_cap(retrofit_clip_outer);
        }
}

// ---------- complete ground floor ----------

module ground_slab() {
    union() {
        cube([body_w,main_d,base_t]);
        // The eased ramp occupies the inner portion of each rear side lane.
        translate([0,main_d,0]) cube([ramp_x0,total_d-main_d,base_t]);
        translate([ramp_x1,main_d,0])
            cube([body_w-ramp_x1,total_d-main_d,base_t]);
    }
}

module ground_perimeter_walls() {
    // Outer safety walls. West side has separate IN/OUT openings at the aisle.
    translate([0,0,base_t]) cube([body_w,ground_wall_t,ground_wall_h]);
    translate([body_w-ground_wall_t,0,base_t])
        cube([ground_wall_t,total_d,ground_wall_h]);
    translate([0,0,base_t]) cube([ground_wall_t,entry_y0,ground_wall_h]);
    translate([0,entry_y1,base_t])
        cube([ground_wall_t,total_d-entry_y1,ground_wall_h]);
    translate([0,total_d-ground_wall_t,base_t])
        cube([ramp_x0,ground_wall_t,ground_wall_h]);
    translate([ramp_x1,total_d-ground_wall_t,base_t])
        cube([body_w-ramp_x1,ground_wall_t,ground_wall_h]);

    // Rear-row enclosure separates parked cars from the ramp and side lanes.
    translate([side_lane,main_d-ground_wall_t,base_t])
        cube([body_w-2*side_lane,ground_wall_t,ground_wall_h]);
    translate([side_lane-ground_wall_t,rear_stall_y0,base_t])
        cube([ground_wall_t,rear_stall_y1-rear_stall_y0,12]);
    translate([body_w-side_lane,rear_stall_y0,base_t])
        cube([ground_wall_t,rear_stall_y1-rear_stall_y0,12]);
}

module full_base_raw() {
    difference() {
        union() {
            ground_slab();
            ground_perimeter_walls();
            columns();
            parking_layout(base_t);
        }
        // Vertical-entry dovetails lock the entrance and lower ramp landing.
        for (yy=[105,153])
            dovetail_slot_x(0,yy,-0.1,entry_tag_d,entry_tag_w,
                              entry_tag_neck,base_t+2);
        for (yy=[ramp_tag_y1,ramp_tag_y2])
            dovetail_slot_x(ramp_x1,yy,-0.1,ramp_join_d,ramp_join_w,
                              ramp_join_neck,base_t+2);
    }
}

module entry_module_raw() {
    union() {
        // The northern 28 mm pad holds the attendant booth outside the lane.
        translate([entry_x0,entry_y0,0])
            cube([80,entry_pad_y1-entry_y0,base_t]);
        // Two 47 mm nominal portals retain 44 mm true clearance each.
        translate([entry_x0,entry_y0,base_t]) cube([80,2,16]);
        translate([entry_x0,entry_y1-2,base_t]) cube([80,2,16]);
        translate([entry_x0,(entry_y0+entry_y1)/2-1,base_t])
            cube([80,2,1.2]);
        // Dovetail tags drop into the west ground tile and resist pull-out.
        for (yy=[105,153])
            dovetail_tag_x(0,yy,0,entry_tag_d,entry_tag_w,
                             entry_tag_neck,base_t);
        direction_arrow(-34,105,base_t,0);
        direction_arrow(-34,153,base_t,180);
        // One tactile speed bump in each 44 mm clear lane.
        translate([-22,84,base_t]) cube([8,42,1.4]);
        translate([-22,131,base_t]) cube([8,42,1.4]);
    }
}

module tile_tabs(x0,x1,y0,y1,tab_e=false,slot_w=false,tab_n=false,slot_s=false,t=3) {
    // Two flush dovetails per seam; 0.3 mm clearance in matching slots.
    if (tab_e) for (yy=[y0+(y1-y0)/3,y0+2*(y1-y0)/3])
        dovetail_tag_x(x1,yy,0,tab_d,tab_w,tab_neck,t);
    if (tab_n) for (xx=[x0+(x1-x0)/3,x0+2*(x1-x0)/3])
        dovetail_tag_y(xx,y1,0,tab_d,tab_w,tab_neck,t);
}

module tile_slots(x0,x1,y0,y1,slot_w=false,slot_s=false,t=3) {
    if (slot_w) for (yy=[y0+(y1-y0)/3,y0+2*(y1-y0)/3])
        dovetail_slot_x(x0,yy,-0.1,tab_d,tab_w,tab_neck,t+2.0);
    if (slot_s) for (xx=[x0+(x1-x0)/3,x0+2*(x1-x0)/3])
        dovetail_slot_y(xx,y0,-0.1,tab_d,tab_w,tab_neck,t+2.0);
}

module base_piece(x0,x1,y0,y1,tab_e=false,slot_w=false,tab_n=false,slot_s=false) {
    translate([-x0,-y0,0])
        difference() {
            union() {
                intersection() {
                    full_base_raw();
                    translate([x0,y0,-0.1])
                        cube([x1-x0,y1-y0,deck_z+2]);
                }
                tile_tabs(x0,x1,y0,y1,tab_e,slot_w,tab_n,slot_s,base_t);
            }
            tile_slots(x0,x1,y0,y1,slot_w,slot_s,base_t);
        }
}

// ---------- removable upper floor ----------

module upper_slab() {
    union() {
        cube([body_w,main_d,deck_t]);
        translate([0,main_d,0]) cube([ramp_x0,total_d-main_d,deck_t]);
        translate([ramp_x1,main_d,0])
            cube([body_w-ramp_x1,total_d-main_d,deck_t]);
    }
}

module upper_parapets() {
    // Long concrete-looking outer fascia, matching the concept render.
    translate([0,0,deck_t]) cube([body_w,2,12]);
    translate([0,0,deck_t]) cube([2,total_d,12]);
    translate([body_w-2,0,deck_t]) cube([2,total_d,12]);
    translate([0,total_d-2,deck_t]) cube([ramp_x0,2,10]);
    translate([ramp_x1,total_d-2,deck_t])
        cube([body_w-ramp_x1,2,10]);

    // Separate parking from the rear ramp and side circulation lanes.
    translate([side_lane,main_d-2,deck_t])
        cube([body_w-2*side_lane,2,5]);
    translate([side_lane-2,rear_stall_y0,deck_t])
        cube([2,rear_stall_y1-rear_stall_y0,5]);
    translate([body_w-side_lane,rear_stall_y0,deck_t])
        cube([2,rear_stall_y1-rear_stall_y0,5]);
}

module full_deck_raw() {
    difference() {
        union() {
            upper_slab();
            upper_parapets();
            parking_layout(deck_t);
        }
        column_key_holes();
        // The upper ramp drops vertically into these two west-facing sockets.
        for (yy=[ramp_tag_y1,ramp_tag_y2])
            dovetail_slot_x(ramp_x0,yy,-0.1,
                              ramp_join_d,ramp_join_w,ramp_join_neck,
                              deck_t+2,dir=-1);
    }
}

module deck_piece(x0,x1,y0,y1,tab_e=false,slot_w=false,tab_n=false,slot_s=false) {
    translate([-x0,-y0,0])
        difference() {
            union() {
                intersection() {
                    full_deck_raw();
                    translate([x0,y0,-0.1]) cube([x1-x0,y1-y0,20]);
                }
                tile_tabs(x0,x1,y0,y1,tab_e,slot_w,tab_n,slot_s,deck_t);
            }
            tile_slots(x0,x1,y0,y1,slot_w,slot_s,deck_t);
        }
}

// ---------- support-free rear ramp ----------

// Vertical easing keeps the maximum grade below 17% and removes abrupt
// bumper-catching breaks at both landings.
// s=0 is the upper landing; s=ramp_length is the ground landing.
ramp_max_slope = ramp_rise/(ramp_length-ramp_transition);
function ramp_drop(s) =
    s <= ramp_transition
        ? ramp_max_slope*s*s/(2*ramp_transition)
        : s <= ramp_length-ramp_transition
            ? ramp_max_slope*(s-ramp_transition/2)
            : ramp_rise
              - ramp_max_slope*(ramp_length-s)*(ramp_length-s)
                /(2*ramp_transition);
function ramp_height(s) = road_z-ramp_drop(s);

function ramp_section_point(x,h,j) =
    j == 0 ? [x,0,0] :
    j == 1 ? [x,ramp_outer_w,0] :
    j == 2 ? [x,ramp_outer_w,h+3] :
    j == 3 ? [x,ramp_outer_w-ramp_curb_w,h+3] :
    j == 4 ? [x,ramp_outer_w-ramp_curb_w,h] :
    j == 5 ? [x,ramp_curb_w,h] :
    j == 6 ? [x,ramp_curb_w,h+3] : [x,0,h+3];

module eased_ramp_piece(stations,s_offset) {
    n = len(stations);
    pts = [for (x=stations) for (j=[0:7])
        ramp_section_point(x,ramp_height(s_offset+x),j)];
    start_face = [[for (j=[0:7]) j]];
    end_face = [[for (j=[7:-1:0]) (n-1)*8+j]];
    side_faces = [for (i=[0:n-2]) for (j=[0:7])
        [(i+1)*8+j, (i+1)*8+((j+1)%8),
         i*8+((j+1)%8), i*8+j]];
    polyhedron(points=pts,
               faces=concat(start_face,end_face,side_faces),
               convexity=8);
}

ramp_w_stations = concat([for (x=[0:5:ramp_transition]) x], [ramp_half]);
ramp_e_stations = concat(
    [0,ramp_length-ramp_transition-ramp_half],
    [for (x=[ramp_length-ramp_transition-ramp_half+5:5:ramp_half]) x]
);

module ramp_w_raw() {
    union() {
        translate([ramp_x0,ramp_y0,0]) eased_ramp_piece(ramp_w_stations,0);
        // Centre keys lock the two ramp halves against horizontal separation.
        for (yy=[ramp_tag_y1,ramp_tag_y2])
            dovetail_tag_x(ramp_mid_x-0.2,yy,0,
                             ramp_join_d+0.2,ramp_join_w,ramp_join_neck,
                             base_t);
        // Upper landing tags engage the removable second-floor deck.
        for (yy=[ramp_tag_y1,ramp_tag_y2])
            dovetail_tag_x(ramp_x0+0.2,yy,deck_z,
                             ramp_join_d+0.2,ramp_join_w,ramp_join_neck,
                             deck_t,dir=-1);
    }
}

module ramp_e_raw() {
    union() {
        difference() {
            translate([ramp_mid_x,ramp_y0,0])
                eased_ramp_piece(ramp_e_stations,ramp_half);
            for (yy=[ramp_tag_y1,ramp_tag_y2])
                dovetail_slot_x(ramp_mid_x,yy,-0.1,
                                  ramp_join_d,ramp_join_w,ramp_join_neck,
                                  base_t+0.4);
        }
        // Lower landing tags lock into the ground-floor base.
        for (yy=[ramp_tag_y1,ramp_tag_y2])
            dovetail_tag_x(ramp_x1-0.2,yy,0,
                             ramp_join_d+0.2,ramp_join_w,ramp_join_neck,
                             base_t);
    }
}

// ---------- entrance equipment shown in the assembled model ----------

module entry_scene() {
    // Three posts and a center post make two clearly separate portals.
    for (y=[83,126,169]) translate([-60,y,base_t]) cube([6,6,35]);
    translate([-60,83,34]) cube([6,92,6]);

    // Independent entrance and exit barriers.
    translate([-50,88,base_t]) cube([10,10,16]);
    translate([-45,93,17]) rotate([0,90,90]) cylinder(h=30,d=4);
    translate([-50,160,base_t]) cube([10,10,16]);
    translate([-45,135,17]) rotate([0,90,90]) cylinder(h=30,d=4);

    // One signal per portal; color can identify IN and OUT after painting.
    translate([-61,105,25]) rotate([90,0,90]) ramp_signal_one();
    translate([-61,153,25]) rotate([90,0,90]) ramp_signal_one();
}

module assembly() {
    color("#555b61") full_base_raw();
    color("#16875f") installed_retrofit_columns();
    color("#555b61") entry_module_raw();
    color("#44494f") ramp_w_raw();
    color("#44494f") ramp_e_raw();
    color("#c2c7cc") translate([0,0,deck_z]) full_deck_raw();
    color("#f2f2ed") entry_scene();
    color("#f2b705") translate([-48,179,base_t]) attendant_booth();
}

// Ground-floor inspection scene.  The upper deck is intentionally omitted so
// parking lines, wheel stops and the complete vehicle route remain visible.
module ground_preview() {
    color("#555b61") full_base_raw();
    color("#16875f") installed_retrofit_columns();
    color("#555b61") entry_module_raw();
    color("#44494f") ramp_w_raw();
    color("#44494f") ramp_e_raw();
    color("#f2f2ed") entry_scene();
    color("#f2b705") translate([-48,179,base_t]) attendant_booth();
}

// ---------- exports: six floor tiles per level, all below 164 mm ----------

if (part == "base_fw") base_piece(0,split_x1,0,split_y,true,false,true,false);
else if (part == "base_fc") base_piece(split_x1,split_x2,0,split_y,true,true,true,false);
else if (part == "base_fe") base_piece(split_x2,body_w,0,split_y,false,true,true,false);
else if (part == "base_rw") base_piece(0,split_x1,split_y,total_d,true,false,false,true);
else if (part == "base_rc") base_piece(split_x1,split_x2,split_y,total_d,true,true,false,true);
else if (part == "base_re") base_piece(split_x2,body_w,split_y,total_d,false,true,false,true);
else if (part == "deck_fw") deck_piece(0,split_x1,0,split_y,true,false,true,false);
else if (part == "deck_fc") deck_piece(split_x1,split_x2,0,split_y,true,true,true,false);
else if (part == "deck_fe") deck_piece(split_x2,body_w,0,split_y,false,true,true,false);
else if (part == "deck_rw") deck_piece(0,split_x1,split_y,total_d,true,false,false,true);
else if (part == "deck_rc") deck_piece(split_x1,split_x2,split_y,total_d,true,true,false,true);
else if (part == "deck_re") deck_piece(split_x2,body_w,split_y,total_d,false,true,false,true);
else if (part == "entry") translate([-entry_x0,-entry_y0,0]) entry_module_raw();
else if (part == "ramp_w") translate([-ramp_x0,-ramp_y0,0]) ramp_w_raw();
else if (part == "ramp_e") translate([-ramp_mid_x,-ramp_y0,0]) ramp_e_raw();
else if (part == "retrofit_column_kit") retrofit_column_kit();
else if (part == "ground_preview") ground_preview();
else assembly();
