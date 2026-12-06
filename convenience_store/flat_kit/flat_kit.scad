// Flat-print revision. Original assembled exterior and dimensions are preserved.
// All dimensions in mm. Assembled datum = original slab front-left bottom.
// Bed coordinates are normalized to XYZ=0 by build_flat_kit.py after export.
use <../store.scad>
part = "assembly";
print_orientation = false;
interactive = true;
$fn = 32; // Match original socket and guardrail tessellation through `use`.
split_x = 150;
split_y = 101;
wall_bottom = 5;
wall_top = 63;
rear_wall_front = 193.6;
key_length = 12;
key_width = 6;
floor_key_thickness = 1;
roof_key_thickness = .8;
key_xy_clearance = .2;
floor_slot_z = .8;
floor_slot_height = 1.4;
roof_slot_z = 63.4;
roof_slot_height = 1.2;
wall_tab_height = 2;
wall_tab_thickness = 1.6;
wall_tab_clearance = .2;

module clip(x0,x1,y0,y1,z0,z1) {
    intersection() {
        children();
        translate([x0,y0,z0]) cube([x1-x0,y1-y0,z1-z0]);
    }
}

module floor_key_slots() {
    // Two keys in each half of the vertical floor seam.
    for(y=[35,72,132,169])
        box(split_x-key_length/2-key_xy_clearance,y-key_width/2-key_xy_clearance,floor_slot_z,
            key_length+2*key_xy_clearance,key_width+2*key_xy_clearance,floor_slot_height);
    // Two keys in each half of the horizontal floor seam.
    for(x=[50,110,190,250])
        box(x-key_width/2-key_xy_clearance,split_y-key_length/2-key_xy_clearance,floor_slot_z,
            key_width+2*key_xy_clearance,key_length+2*key_xy_clearance,floor_slot_height);
}

module wall_tab_slots() {
    // Left wall B1/B2.
    for(y=[50,140])
        box(6.4-wall_tab_clearance,y-wall_tab_clearance,2.8,
            wall_tab_thickness+2*wall_tab_clearance,8+2*wall_tab_clearance,2.4);
    // Right wall B3 and glazed corner C3.
    for(y=[35,85,150])
        box(292-wall_tab_clearance,y-wall_tab_clearance,2.8,
            wall_tab_thickness+2*wall_tab_clearance,8+2*wall_tab_clearance,2.4);
    // Back wall B4/B5.
    for(x=[50,105,190,245])
        box(x-wall_tab_clearance,194-wall_tab_clearance,2.8,
            8+2*wall_tab_clearance,wall_tab_thickness+2*wall_tab_clearance,2.4);
    // Front façade C1/C2.
    for(x=[50,110,190,250])
        box(x-wall_tab_clearance,20.4-wall_tab_clearance,2.8,
            8+2*wall_tab_clearance,wall_tab_thickness+2*wall_tab_clearance,2.4);
}

module floor_piece(x0,x1,y0,y1) {
    difference() {
        clip(x0,x1,y0,y1,0,wall_bottom) shell();
        floor_key_slots();
        wall_tab_slots();
    }
}

module wall_tabs(id) {
    color("#D9D5C9") {
        if(id=="B1_wall_left_front") box(6.4,50,3,wall_tab_thickness,8,wall_tab_height);
        if(id=="B2_wall_left_rear") box(6.4,140,3,wall_tab_thickness,8,wall_tab_height);
        if(id=="B3_wall_right") for(y=[85,150]) box(292,y,3,wall_tab_thickness,8,wall_tab_height);
        if(id=="B4_wall_back_left") for(x=[50,105]) box(x,194,3,8,wall_tab_thickness,wall_tab_height);
        if(id=="B5_wall_back_right") for(x=[190,245]) box(x,194,3,8,wall_tab_thickness,wall_tab_height);
    }
    color("#F2EFE2") {
        if(id=="C1_front_left") for(x=[50,110]) box(x,20.4,3,8,wall_tab_thickness,wall_tab_height);
        if(id=="C2_front_right") for(x=[190,250]) box(x,20.4,3,8,wall_tab_thickness,wall_tab_height);
        if(id=="C3_corner_frame") box(292,35,3,wall_tab_thickness,8,wall_tab_height);
    }
}

module roof_key_slots() {
    for(y=[50,80,140,170])
        box(split_x-key_length/2-key_xy_clearance,y-key_width/2-key_xy_clearance,roof_slot_z,
            key_length+2*key_xy_clearance,key_width+2*key_xy_clearance,roof_slot_height);
    for(x=[50,110,190,250])
        box(x-key_width/2-key_xy_clearance,108-key_length/2-key_xy_clearance,roof_slot_z,
            key_width+2*key_xy_clearance,key_length+2*key_xy_clearance,roof_slot_height);
}

module roof_piece(x0,x1,y0,y1) {
    difference() {
        clip(x0,x1,y0,y1,60,70) roof();
        roof_key_slots();
    }
}

module floor_key() { color("#77736F") cube([key_length,key_width,floor_key_thickness]); }
module roof_key() { color("#494443") cube([key_length,key_width,roof_key_thickness]); }

module floor_keys_assembly() {
    for(y=[35,72,132,169]) translate([split_x-key_length/2,y-key_width/2,1]) floor_key();
    for(x=[50,110,190,250]) color("#77736F")
        box(x-key_width/2,split_y-key_length/2,1,key_width,key_length,floor_key_thickness);
}
module roof_keys_assembly() {
    for(y=[50,80,140,170]) translate([split_x-key_length/2,y-key_width/2,63.6]) roof_key();
    for(x=[50,110,190,250]) color("#494443")
        box(x-key_width/2,108-key_length/2,63.6,key_width,key_length,roof_key_thickness);
}

module kit_part(id) {
    if(id=="A1_floor_front_left") floor_piece(0,split_x,0,split_y);
    else if(id=="A2_floor_front_right") floor_piece(split_x,300,0,split_y);
    else if(id=="A3_floor_rear_left") floor_piece(0,split_x,split_y,202);
    else if(id=="A4_floor_rear_right") floor_piece(split_x,300,split_y,202);
    else if(id=="B1_wall_left_front") union(){clip(6,8.4,22.4,split_y,wall_bottom,wall_top) shell();wall_tabs(id);}
    else if(id=="B2_wall_left_rear") union(){clip(6,8.4,split_y,rear_wall_front,wall_bottom,wall_top) shell();wall_tabs(id);}
    else if(id=="B3_wall_right") union(){clip(291.6,294,50,rear_wall_front,wall_bottom,wall_top) shell();wall_tabs(id);}
    else if(id=="B4_wall_back_left") union(){clip(6,split_x,rear_wall_front,196,wall_bottom,wall_top) shell();wall_tabs(id);}
    else if(id=="B5_wall_back_right") union(){clip(split_x,294,rear_wall_front,196,wall_bottom,wall_top) shell();wall_tabs(id);}
    else if(id=="C1_front_left") union(){clip(0,split_x,0,50,0,70) facade();wall_tabs(id);}
    else if(id=="C2_front_right") union(){clip(split_x,300,0,50,0,70) facade();wall_tabs(id);}
    else if(id=="C3_corner_frame") union(){side_return();wall_tabs(id);}
    else if(id=="D1_roof_front_left") roof_piece(0,split_x,0,108);
    else if(id=="D2_roof_front_right") roof_piece(split_x,300,0,108);
    else if(id=="D3_roof_rear_left") roof_piece(0,split_x,108,202);
    else if(id=="D4_roof_rear_right") roof_piece(split_x,300,108,202);
    else if(id=="E1_guardrail") rail_at(0);
    else if(id=="E2_door_mat") mat();
    else if(id=="F1_door_track_lower") door_track_lower();
    else if(id=="F2_door_track_upper") door_track_upper();
    else if(id=="F3_sliding_door_leaf") door_leaf_frame(0,true);
    else if(id=="G1_glass_left") clip(0,split_x,0,50,0,70) glass_front();
    else if(id=="G2_glass_right") clip(split_x,300,0,50,0,70) glass_front();
    else if(id=="G3_glass_corner") glass_side();
    else if(id=="G4_door_clear_insert") door_leaf_glass(0);
    // Optional backing strips for gluing the four roof quarters together.
    else if(id=="J1_roof_joiner") color("#494443") cube([30,10,1.2]);
    else if(id=="K1_floor_key") floor_key();
    else if(id=="K2_roof_key") roof_key();
    else if(id=="R1_cap_front_left") roof_locator("R1");
    else if(id=="R2_cap_front_right") roof_locator("R2");
    else if(id=="R3_cap_rear_left") roof_locator("R3");
    else if(id=="R4_cap_rear_right") roof_locator("R4");
    else if(id=="R5_cap_left_front") roof_locator("R5");
    else if(id=="R6_cap_left_rear") roof_locator("R6");
    else if(id=="R7_cap_right_front") roof_locator("R7");
    else if(id=="R8_cap_right_rear") roof_locator("R8");
    else assert(false,str("Unknown kit part: ",id));
}

// Kept separate so the split geometry can be compared with the original by CSG.
module split_shell() {
    for(id=["A1_floor_front_left","A2_floor_front_right","A3_floor_rear_left","A4_floor_rear_right",
            "B1_wall_left_front","B2_wall_left_rear","B3_wall_right","B4_wall_back_left","B5_wall_back_right"])
        kit_part(id);
}
module split_roof() {
    for(id=["D1_roof_front_left","D2_roof_front_right","D3_roof_rear_left","D4_roof_rear_right"])
        kit_part(id);
}
module kit_assembly(open=0) {
    split_shell(); split_roof();
    kit_part("C1_front_left"); kit_part("C2_front_right"); kit_part("C3_corner_frame");
    floor_keys_assembly(); roof_keys_assembly();
    roof_locator(); glass_front(); glass_side(); glazing_details();
    door_system(open,true); rails(); mat();
}
module exploded() {
    translate([-5,-6,0]) kit_part("A1_floor_front_left");
    translate([5,-6,0]) kit_part("A2_floor_front_right");
    translate([-5,6,0]) kit_part("A3_floor_rear_left");
    translate([5,6,0]) kit_part("A4_floor_rear_right");
    translate([-30,-8,18]) kit_part("B1_wall_left_front");
    translate([-30,8,18]) kit_part("B2_wall_left_rear");
    translate([30,0,18]) kit_part("B3_wall_right");
    translate([-6,32,18]) kit_part("B4_wall_back_left");
    translate([6,32,18]) kit_part("B5_wall_back_right");
    translate([-6,-46,16]) kit_part("C1_front_left");
    translate([6,-46,16]) kit_part("C2_front_right");
    translate([32,-24,16]) kit_part("C3_corner_frame");
    translate([-7,-10,74]) kit_part("D1_roof_front_left");
    translate([7,-10,74]) kit_part("D2_roof_front_right");
    translate([-7,10,74]) kit_part("D3_roof_rear_left");
    translate([7,10,74]) kit_part("D4_roof_rear_right");
    translate([0,0,11]) floor_keys_assembly();
    translate([0,0,12]) roof_keys_assembly();
    translate([0,0,70]) roof_locator();
    translate([0,-15,8]) door_system(1,true);
    translate([0,-22,8]) rails();
    translate([0,-22,8]) mat();
}

// Each outward detailed face points upward. No walls are printed upright.
if(part=="assembly") kit_assembly();
else if(part=="assembly_open") kit_assembly(1);
else if(part=="exploded") exploded();
else if(print_orientation && (part=="B1_wall_left_front" || part=="B2_wall_left_rear"))
    rotate([0,90,0]) kit_part(part);
else if(print_orientation && (part=="B3_wall_right" || part=="C3_corner_frame" || part=="G3_glass_corner"))
    rotate([0,-90,0]) kit_part(part);
else if(print_orientation && (part=="B4_wall_back_left" || part=="B5_wall_back_right"))
    rotate([90,0,0]) kit_part(part);
else if(print_orientation && (part=="C1_front_left" || part=="C2_front_right" || part=="E1_guardrail" || part=="F3_sliding_door_leaf" || part=="G1_glass_left" || part=="G2_glass_right" || part=="G4_door_clear_insert"))
    rotate([-90,0,0]) kit_part(part);
else kit_part(part);
