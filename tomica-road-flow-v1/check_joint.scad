include <model.scad>
mode="LL";
module mesh(which){import(str("output/bend_",which,"_15_assembly_coordinates.stl"));}
intersection(){
 mesh("left");
 p=pose(160,1);
 translate([p[0],p[1],0])rotate([0,0,15])mesh(mode=="LL"?"left":"right");
}
