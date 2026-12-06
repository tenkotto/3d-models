// Lift-off roadwork scene. Nominal 1:64. No modification to existing kit parts.
// Fixed pipe: Japan water-distribution PE DN150 / OD180 reference, simplified.
// Standalone floor-use module, NOT a v5 dovetail road connector.
part="road_base";
$fn=48;
W=160; D=112; deck=6.4; lip=.4; run=64; floor_z=2;
plate_l=47.625; plate_w=23.8125; plate_t=1; gap=.3;
cx=80; cy=30;
function smooth(t)=t*t*(3-2*t);
function surface(x)=lip+(deck-lip)*smooth(min(x,W-x,run)/run);
module rr(w,d,r){hull()for(x=[r,w-r],y=[r,d-r])translate([x,y])circle(r=r);}
module prism(profile,width){translate([0,width,0])rotate([90,0,0])linear_extrude(width)polygon(profile);}
module road_solid(){intersection(){
 prism(concat([[0,0],[W,0]],[for(x=[W:-1:0])[x,surface(x)]]),D);
 linear_extrude(deck+.4)rr(W,D,2);
}}
module stripe(x0,x1,y,width=2){translate([0,y,0])
 prism(concat([for(x=[x0:1:x1])[x,surface(x)-.03]],
              [for(x=[x1:-1:x0])[x,surface(x)+.3]]),width);
}
module excavation(){
 // Positive location from a shallow recess; no clips or friction lock.
 translate([cx-plate_w/2-gap,cy-plate_l/2-gap,deck-plate_t])
 linear_extrude(2)rr(plate_w+2*gap,plate_l+2*gap,.4+gap);
 translate([70.5,9,floor_z])linear_extrude(8)rr(19,42,1);
 // Two open scoops: grip plate edges, not the tiny lifting holes.
 for(y=[cy-plate_l/2-gap,cy+plate_l/2+gap])
 translate([cx,y,floor_z])cylinder(h=8,r=7);
}
module pipe(){
 // Half-buried, fused to the floor. No removable small pipe or rubble.
 translate([cx,8,2])rotate([-90,0,0])cylinder(h=44,r=1.40625);
 for(y=[19,39])translate([cx,y,2])rotate([-90,0,0])cylinder(h=2,r=1.8);
}
module road_base(){union(){
 difference(){union(){
  road_solid();
  for(interval=[[0,65],[95,160]])stripe(interval[0],interval[1],4.8);
  stripe(0,160,106);
  for(interval=[[14,32],[40,58],[102,120],[128,146]])stripe(interval[0],interval[1],55);
 }excavation();}
 pipe();
}}
module fit_coupon(){translate([-64,1,0])difference(){
 translate([64,-1,0])linear_extrude(deck)rr(32,62,1);
 excavation();
}}
if(part=="road_base")road_base();
else if(part=="fit_coupon")fit_coupon();
else assert(false,"Unknown part");
