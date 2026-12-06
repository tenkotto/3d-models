// Construction Zone v1 — millimetres. All selected parts are in PRINT orientation.
// Upright assembly is generated separately from these final meshes by build.py.
part = "cone";
$fn = 48;
stem_w = 4;
stem_t = 3;
socket_clearance = 0.4; // total gap, 0.2 mm per side

module rounded_rect(w,d,r=1) {
    hull() for(x=[r,w-r], y=[r,d-r]) translate([x,y]) circle(r=r);
}
module slab(w,d,h,r=1) { linear_extrude(h) rounded_rect(w,d,r); }

module foot(gap=socket_clearance) {
    difference() {
        slab(10,14,4,1.5);
        // 1 mm floor; straight insertion from above; no support ceiling.
        translate([5-(stem_w+gap)/2,7-(stem_t+gap)/2,1])
            cube([stem_w+gap,stem_t+gap,3.1]);
        // Mouth chamfer helps avoid scraping the stem.
        translate([5,7,3.6]) linear_extrude(.5,scale=[1.16,1.20])
            square([stem_w+gap,stem_t+gap],center=true);
    }
}
module cone() {
    union() {
        slab(10,10,1.6,1.2);
        translate([5,5,1.5]) cylinder(h=12.5,r1=3.8,r2=1.1);
    }
}
module barrier_profile() {
    difference() {
        union() {
            translate([0,7]) rounded_rect(28,9,1);
            translate([4,0]) square([4,12]);
            translate([20,0]) square([4,12]);
            translate([27.5,10.2]) square([4.5,4]);
        }
        translate([-.1,10]) square([4.5,4.4]);
    }
}
module barrier() {
    linear_extrude(3) barrier_profile();
    // Raised stripes can be painted or printed with a swap above z=3.
    translate([0,0,2.99]) linear_extrude(.61)
        intersection() {
            translate([6,8]) square([20,7]);
            union() for(x=[-8:8:40])
                polygon([[x,8],[x+3,8],[x+8,15],[x+5,15]]);
        }
}
module sign_profile() {
    union() {
        translate([0,18]) rounded_rect(26,18,1.5);
        translate([11,0]) square([4,21]);
    }
}
module arrow_symbol() {
    polygon([[3,26],[15,26],[15,22],[23,27],[15,32],[15,28],[3,28]]);
}
module sign(kind="closed") {
    linear_extrude(3) sign_profile();
    translate([0,0,2.99]) linear_extrude(.61) {
        if(kind=="closed") {
            // No-entry symbol; plain reverse accepts the DETOUR sticker.
            translate([13,27]) difference() { circle(r=6.5); circle(r=5.1); }
            translate([7,26.2]) square([12,1.6]);
        } else if(kind=="left") translate([26,0]) mirror([1,0]) arrow_symbol();
        else arrow_symbol();
    }
}
module signal(active="stop") {
    linear_extrude(3) union() {
        translate([0,18]) rounded_rect(14,24,1.5);
        translate([5,0]) square([4,21]);
    }
    // Three large paintable lamps. Active lamp has an extra raised centre.
    for(y=[23,30,37]) translate([7,y,2.99]) cylinder(h=.61,r=2.5);
    translate([7,active=="stop" ? 37 : 23,3.59]) cylinder(h=.41,r=1.4);
}
module road_plate() {
    // 5 mm bevel on all sides, .4 mm nose; no hidden cavity/bridges.
    hull() {
        slab(50,36,.4,1);
        translate([5,5,0]) slab(40,26,1.6,1);
    }
}
module generator() {
    difference() {
        slab(26,16,16,1.5);
        // Vertical ventilation slots are shallow recesses, not loose pieces.
        for(x=[4:3:22]) translate([x,-.1,4]) cube([1.2,.9,8]);
        translate([3,15.2,5]) cube([12,1,7]);
    }
    translate([8,6,15.9]) slab(10,4,2.1,1); // solid carry grip
    translate([21,11,15.9]) cylinder(h=.9,r=1.6);
}
module tray() {
    difference() {
        slab(160,116,30,3);
        translate([2,2,2.4]) slab(156,112,28,1);
    }
    // Six open cells; all walls rise directly from the base.
    for(x=[55,109]) translate([x,2,2.3]) cube([2,112,21.7]);
    translate([2,57,2.3]) cube([156,2,21.7]);
}
module test_stem() {
    cube([4,14,3]);
    translate([-2,10,0]) slab(8,8,3,1);
}

if(part=="cone") cone();
else if(part=="foot") foot();
else if(part=="foot_tight") foot(.25);
else if(part=="foot_loose") foot(.6);
else if(part=="test_stem") translate([2,0,0]) test_stem();
else if(part=="barrier") barrier();
else if(part=="reversible_sign") sign("closed");
else if(part=="arrow_left") sign("left");
else if(part=="arrow_right") sign("right");
else if(part=="signal_stop") signal("stop");
else if(part=="signal_go") signal("go");
else if(part=="road_plate") road_plate();
else if(part=="generator") generator();
else if(part=="storage_tray") tray();
else assert(false,"Unknown part");
