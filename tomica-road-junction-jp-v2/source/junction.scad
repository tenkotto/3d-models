// Japanese two-way streets, dimensions in mm. Assembly datum is the junction centre.
part = "assembly";
road = 2.4;
paint = 0.2;
curb = 47.5;
walk_top = 4.0;
join = 68;
cross_start = 70.5;
cross_length = 62.5;
stripe = 0.45*1000/64;
gap = 0.45*1000/64;
setback = 16;
stop_width = 4.7;
$fn = 96;

module slab(points, h) { linear_extrude(h) polygon(points); }
module line(x,y,l,w) { translate([x,y,road-0.05]) cube([l,w,paint+0.05]); }
module four() { for(a=[0:90:270]) rotate(a) children(); }
module both_sides() { children(); mirror([0,1,0]) children(); }

// Shave old raised paint only. The original upper and lower connector steps are retained.
module bare_straight() {
    intersection() {
        translate([-95.5,-56,0]) import("flat_straight.stl");
        translate([-100,-60,-1]) cube([200,120,road+1]);
    }
}
module bare_cross() {
    intersection() {
        translate([-95.5,-95.5,0]) import("flat_cross.stl");
        translate([-100,-100,-1]) cube([200,200,road+1]);
    }
}
module zebra(x) {
    for(i=[-3:3]) line(x,i*(stripe+gap)-stripe/2,cross_length,stripe);
}
module key2d() {
    polygon([[-1,-5],[2,-5],[6,-7.4],[9,-7.4],[10,-6.4],
             [10,6.4],[9,7.4],[6,7.4],[2,5],[-1,5]]);
}
module keys(extra=0) {
    for (y=[-25,25]) translate([join,y]) rotate(180) offset(delta=extra) key2d();
}
// Quarter-round kerb returns at the corners. A small inset leaves a visible expansion joint.
module corner_walk(reach) {
    translate([0,0,road-0.05]) linear_extrude(walk_top-road+0.05)
        intersection() {
            translate([curb+17,curb+17]) offset(r=17) square([60,60]);
            square([reach,reach]);
        }
}
module centre() {
    difference() {
        translate([-join,-join,0]) cube([2*join,2*join,road]);
        four() translate([0,0,-0.1]) linear_extrude(road+0.2) keys(0.25);
    }
    four() corner_walk(join);
}

// A sloped curb cut across the width of the zebra. The lip rises 0.2 mm from the asphalt.
module curb_cut(x,span) {
    hull() {
        translate([x-2,curb-1,road+0.2]) cube([span+4,1,4]);
        translate([x+2,curb+9,walk_top]) cube([span-4,1,4]);
    }
}
module landing(outline,x,span) {
    difference() {
        translate([0,0,road-0.05]) slab(outline,walk_top-road+0.05);
        curb_cut(x,span);
    }
}
// Relief follows the curb ramp. Widened dots are a print adaptation for a 0.4 mm nozzle.
module warning_blocks(x, span, dots=false) {
    pitch=4.6875;
    for(i=[0:11], j=[0:1]) {
        u=x+span/2+(i-6)*pitch;
        v=curb+pitch*(1+j);
        if(dots)
            for(dx=[1.2,3.4], dy=[1.2,3.4])
                translate([u+dx,v+dy]) circle(d=1.05,$fn=10);
        else
            translate([u+0.18,v+0.18]) square([pitch-0.36,pitch-0.36]);
    }
}
module side_walk(outline,x,span) {
    landing(outline,x,span);
    for(dots=[false,true]) intersection() {
        translate([0,0,dots ? 0.4 : 0.2]) landing(outline,x,span);
        linear_extrude(6) warning_blocks(x,span,dots);
    }
}
module arm() {
    x0=join+0.12;
    // Taper only the sidewalk outside the road. The last 20 mm carry the original joint.
    outline=[[x0,-68],[134,-68],[149,-56],[149,56],[134,68],[x0,68]];
    difference() {
        slab(outline,road);
        translate([140,-55,-1]) cube([24,110,5]);
    }
    linear_extrude(road) keys();
    intersection(){
        translate([80,0,0]) bare_straight();
        translate([139,-60,-1]) cube([45,120,6]);
    }
    both_sides() side_walk([[x0,curb],[146,curb],[146,55.5],[133.5,68],[x0,68]],
                            cross_start,cross_length);
    zebra(cross_start);
    // Vehicles arriving from the east travel west in the southern lane.
    line(cross_start+cross_length+setback,-45,stop_width,43.5);
    line(cross_start+cross_length+2,-1.2,23,2.4);
}
module straight_walk() {
    bare_straight();
    both_sides() {
        slab([[-61,55],[-45,68],[45,68],[61,55]],road);
        side_walk([[-60,curb],[60,curb],[60,55.5],[45,68],[-45,68],[-60,55.5]],
                  -cross_length/2,cross_length);
    }
    zebra(-cross_length/2);
    for (a=[0,180]) rotate(a) {
        line(cross_length/2+setback,-45,stop_width,43.5);
        line(cross_length/2+4,-1.2,38,2.4);
        both_sides() line(61.5,45.3,12,2.4);
    }
}
module plain_cross() {
    bare_cross();
    four() {
        corner_walk(76);
        line(51,-1.2,24,2.4);
    }
}
if(part=="centre") centre();
if(part=="approach") arm();
if(part=="straight_crosswalk") straight_walk();
if(part=="compact_cross") plain_cross();
if(part=="assembly") {centre(); four() arm();}
