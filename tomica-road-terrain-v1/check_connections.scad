// Symmetric-difference checks of retained connector end zones.
use <model.scad>
name="gentle_hill";
module mask(){
 if(name=="hill_curve")difference(){translate([-5,-5,-1])cube([170,170,20]);wedge(13.9,76.1);}
 else union(){translate([-5,-5,-1])cube([35.9,122,20]);translate([160.1,-5,-1])cube([36,122,20]);}
}
module original(){import(name=="hill_curve"?"reference/curve.stl":"reference/straight.stl");}
module derived(){import(str("parts/",name,".stl"));}
intersection(){mask();union(){difference(){original();derived();}difference(){derived();original();}}}
