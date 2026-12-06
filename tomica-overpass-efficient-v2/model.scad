// mm; nominal 1:64 scenery. Original road geometry is retained at ground entries.
part="ramp_1";
// Experiment only: this cavity used MORE filament at 5% infill (238 vs 231 g).
// The canonical print files therefore retain the original envelope.
lightweight=false;
rise=78;run=800;flat=24;deck_bottom=74.4;deck_thickness=6;
function smooth(t)=let(q=max(0,min(1,t)))q*q*(3-2*q);
function road_z(s)=2.4+rise*smooth((s-flat)/(run-2*flat));
function rail_height(s)=16*smooth((s-flat)/40);
module source(){import("reference/straight.stl");}
module footprint(){projection(cut=true)translate([0,0,-2.0])source();}
module markings(){
 for(y=[8,101])translate([21.5,y])square([148,3]);
 for(x=[23.5,63.5,103.5,143.5])translate([x,54.5])square([24,3]);
}
module envelope(i,extra=0,rail=false){
 // A planar cross-section extruded across the road avoids twisted top quads.
 // Rotation maps profile (x,z) to world (x,y,z), spanning y=-1..113.
 translate([0,113,0])rotate([90,0,0])linear_extrude(114)
 polygon(concat([[0,0],[191,0]],
 [for(j=[382:-1:0])let(x=j*.5,s=i*160+x-15.5)
 [x,road_z(s)+extra+(rail?rail_height(s):0)]]));
}
module tall_footprint(){linear_extrude(110)footprint();}
module shaped(i,extra=0){intersection(){tall_footprint();envelope(i,extra);}}
module ramp_body(i){
 union(){
  if(i==0){
   intersection(){source();translate([-1,-1,-1])cube([40.5,114,10]);}
   intersection(){shaped(i);translate([39,-1,-1])cube([160,114,120]);}
  }else shaped(i);
  intersection(){shaped(i,.4);linear_extrude(110)markings();
   if(i==0)translate([39,-1,-1])cube([160,114,120]);
  }
  for(y=[0,109])intersection(){
   envelope(i,0,true);tall_footprint();
   translate([17.5,y,0])cube([156,3,110]);
  }
  if(i==4)for(y=[0,100]){
   // Ground-supported abutment bearing shelves; no printed cantilever.
   translate([175.1,y,0])cube([12.4,12,deck_bottom]);
   translate([179.5,y+3,deck_bottom-.1])cube([4,6,2.1]);
  }
 }
}
// Bottom-open gable cavity in the two highest ramps. The 45 degree roof
// closes gradually; no large flat ceiling is left to bridge. End joints,
// bearing shelves and pegs are outside the cut. Units are millimetres.
module cavity(i){
 apex=road_z(i*160+95.5-15.5)-4;
 translate([0,109,0])rotate([90,0,0])linear_extrude(106)
 polygon(concat([[36,-1],[155,-1]],
 [for(j=[310:-1:72])let(x=j*.5)
 [x,min(road_z(i*160+x-15.5)-3.2,apex-abs(x-95.5))]]));
}
module ramp(i){
 difference(){ramp_body(i);if(lightweight && i>=3)cavity(i);}
}
module bridge(){
 difference(){
  union(){
   linear_extrude(deck_thickness)footprint();
   translate([0,0,deck_thickness-.1])linear_extrude(.5)markings();
   for(y=[0,109])translate([17.5,y,deck_thickness-.1])cube([156,3,16.1]);
  }
  for(x=[21.5,169.5])for(y=[6,106])translate([x-2.3,y-3.3,-.1])cube([4.6,6.6,2.4]);
 }
}
module coupon(male=true){
 if(male){cube([40,40,4]);translate([18,17,3.9])cube([4,6,2.1]);}
 else difference(){cube([40,40,6]);translate([17.7,16.7,-.1])cube([4.6,6.6,2.4]);}
}
if(part=="ramp_1")ramp(0);
if(part=="ramp_2")ramp(1);
if(part=="ramp_3")ramp(2);
if(part=="ramp_4")ramp(3);
if(part=="ramp_5_abutment")ramp(4);
if(part=="bridge_deck")bridge();
if(part=="fit_male")coupon();
if(part=="fit_female")coupon(false);
