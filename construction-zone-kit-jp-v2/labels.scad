// Outlined label art extracted from the same CAD geometry, not product photographs.
use <kit.scad>
$fn=40;
layer="work_red";
module face(kind){projection(cut=true)translate([0,0,-3.2])sign(kind);}
module black_region(){translate([1.5,18.05])square([7.2,5.9]);}
if(layer=="work_red")difference(){face("work");black_region();}
else if(layer=="work_black")intersection(){face("work");black_region();}
else if(layer=="closed_red")face("closed");
else if(layer=="barrier_text")text("安全＋第一",size=2.05,font="Hiragino Sans:style=W8",halign="center",valign="center",spacing=.92);
