// OpenSCAD, mm. The curve starts at the origin heading along +X.
part = "assembly"; // t_junction, curve_45, or assembly
road = 2.4;
half_width = 56;
turn = 45;
lead = 20;
grid = 160;
radius = grid - lead / tan(turn/2);
arc_length = radius * PI * turn / 180;
length = 2*lead + arc_length;
exit_pos = [grid*sin(turn), grid*(1-cos(turn))];

module bare(file, shift) {
    intersection() {
        translate(shift) import(file, convexity=8);
        translate([-300,-300,-1]) cube([600,600,road+1]);
    }
}
module t_base() {
    intersection() {
        bare("flat_cross.stl",[-95.5,-95.5,0]);
        translate([-100,-half_width,-1]) cube([200,160,6]);
    }
}
module top_rect(x,y,l,w,h) {
    translate([x,y,road-0.05]) cube([l,w,h+0.05]);
}
module corner() {
    translate([0,0,road-0.05]) linear_extrude(1.65)
        intersection() {
            translate([64.5,64.5]) offset(r=17,$fn=96) square([60,60]);
            square([76,76]);
        }
}
module t_junction() {
    t_base();
    corner();
    mirror([1,0,0]) corner();
    // Continue the opposing sidewalk across the entire closed side.
    top_rect(-65,-55,130,7.5,1.6);
    for (a=[0,180]) rotate(a) top_rect(51,-1.2,24,2.4,0.2);
    top_rect(-1.2,55,2.4,19,0.2);
    // Approaching from the north, the incoming Japanese lane lies to the east.
    top_rect(1.5,57,43.5,4.7,0.2);
}
function point(s,d) =
    s < lead ? [s,d] :
    s > lead+arc_length ? exit_pos + (s-length)*[cos(turn),sin(turn)] + d*[-sin(turn),cos(turn)] :
    let(a=(s-lead)/radius*180/PI)
        [lead+(radius-d)*sin(a),radius-(radius-d)*cos(a)];
// Include both tangencies explicitly in every range that crosses them.
function stations(a,b) = concat([a], [for(i=[0:90])
    let(s=lead+arc_length*i/90) if(s>a+0.000001 && s<b-0.000001) s], [b]);
module strip(a,b,inner,outer,height) {
    ss=stations(a,b);
    linear_extrude(height) polygon(concat(
        [for(s=ss) point(s,inner)],
        [for(i=[len(ss)-1:-1:0]) point(ss[i],outer)]));
}
module end_stub() {
    intersection() {
        bare("flat_straight.stl",[-15.5,-56,0]);
        translate([-17,-57,-1]) cube([17+lead-1,114,5]);
    }
}
module at_exit() {
    translate(exit_pos) rotate(turn) children();
}
module curve_45() {
    end_stub();
    at_exit() rotate(180) end_stub();
    strip(lead-2,length-lead+2,-half_width,half_width,road);
    translate([0,0,road-0.05]) {
        for(d=[-48,45]) strip(6,length-6,d,d+3,0.45);
        // A symmetric dash pattern repeats across each mating face.
        for(i=[0:2]) let(mid=(i+0.5)*length/3)
            strip(mid-12,mid+12,-1.5,1.5,0.45);
    }
}
if(part=="t_junction") t_junction();
if(part=="curve_45") curve_45();
if(part=="assembly") {
    translate([-155,30]) t_junction();
    curve_45();
    at_exit() curve_45();
}
