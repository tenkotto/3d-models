// Upper approach panels and their two identical side frames. Units: mm.
// Source surfaces are the validated v2 meshes in assembly coordinates.
stage = 5;
piece = "panel";
print_pose = true;
names = ["ramp_2","ramp_3","ramp_4","ramp_5_abutment"];
function surface(x) = let(t = max(0,min(1,((stage-1)*160+x-15.5-24)/752)))
    2.4+78*t*t*(3-2*t);
slope = (surface(191)-surface(0))/191;
intercept = min([for(x=[0:0.5:191]) surface(x)-slope*x])-3.5;
function seat(x) = intercept+slope*x;
module across(width) {
    translate([0,width,0]) rotate([90,0,0]) linear_extrude(width) children();
}
module panel_blank() {
    intersection() {
        import(str("source/",names[stage-2],".stl"));
        translate([0,-1,0]) across(114)
            polygon([[-1,seat(-1)],[192,seat(192)],[192,105],[-1,105]]);
    }
}
module key(x,y,slack=0) {
    x0=x-slack; x1=x+9+slack;
    translate([0,y-slack,0]) across(4+2*slack)
        polygon([[x0,seat(x0)-0.15],[x1,seat(x1)-0.15],
                 [x1,seat(x1)+2+slack],[x0,seat(x0)+2+slack]]);
}
module panel() {
    difference() {
        panel_blank();
        for(x=[42,145], y=[2,102]) key(x,y,0.3);
        // Bearing pads and pegs belong entirely to the frames.
        if(stage==5) for(y=[-0.01,99.999])
            translate([175.09,y,-1]) cube([12.42,12.011,77.401]);
    }
}
module frame() {
    last=stage==5;
    union() {
        across(8) union() {
            polygon([[34,seat(34)-4],[163,seat(163)-4],[163,seat(163)],[34,seat(34)]]);
            for(x=[35,153]) polygon([[x,0],[x+7,0],[x+7,seat(x+7)],[x,seat(x)]]);

            polygon([[40,1],[49,1],[158,seat(158)-2],[148,seat(148)-2]]);
        }
        translate([34,0,0]) cube([19,12,3.4]);
        translate([146,0,0]) cube([last ? 41.5 : 17,12,3.4]);
        for(x=[42,145]) key(x,2);
        if(last) {
            translate([175.1,0,0]) cube([12.4,12,74.4]);
            translate([179.5,3,74.39]) cube([4,6,2.01]);
        }
    }
}
if(piece=="panel") {
    if(print_pose) rotate([0,atan(slope),0]) translate([0,0,-intercept]) panel();
    else panel();
}
if(piece=="frame") {
    if(print_pose) rotate([90,0,0]) frame();
    else frame();
}
