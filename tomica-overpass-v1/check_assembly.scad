// Diagnostic intersections only; never print this output.
mode="joint";joint=0;lift=.001;
names=["ramp_1","ramp_2","ramp_3","ramp_4","ramp_5_abutment"];
module mesh(n){import(str("parts/",n,".stl"));}
module west(){translate([-15.5,0,0])mesh("ramp_5_abutment");}
module east(){translate([495.5,112,0])rotate([0,0,180])mesh("ramp_5_abutment");}
module deck(z=0){translate([144.5,0,74.4+z])mesh("bridge_deck");}
if(mode=="joint")intersection(){mesh(names[joint]);translate([160,0,0])mesh(names[joint+1]);}
if(mode=="foot")intersection(){mesh("ramp_1");translate([-160,0,0])import("reference/straight.stl");}
if(mode=="lift")intersection(){deck(lift);union(){west();east();}}
if(mode=="underpass")intersection(){
 union(){west();east();deck();}
 // 129 mm continuous corridor, including the inward-projecting road tabs;
 // measured upward from the 2.8 mm raised line, with 0.001 mm contact epsilon.
 translate([175.501,-250,2.8])cube([128.998,600,71.599]);
}
if(mode=="coupon")intersection(){
 import("optional/fit_male.stl");translate([0,0,4.001])import("optional/fit_female.stl");
}
