// Fill only the nonfunctional bottom recess. Preserve the road outline,
// through-open connectors, top surface, markings and assembled dimensions.
source_file="reference/v5/straight.stl";
component_files=[];
mode="filled";
// Clip unsupported marking/corner overhangs to the road body's outline.
clip_top=false;
finished_file="parts/v5/straight.stl";
module original(){
 if(len(component_files)>0)union(){for(file=component_files)import(file);}
 else import(source_file);
}
module outline(){offset(delta=0)projection(cut=true)translate([0,0,-2.0])original();}
module full_outline(){union(){outline();projection(cut=true)translate([0,0,-.2])original();}}
module filled(){union(){
 if(clip_top)intersection(){original();linear_extrude(110)full_outline();}
 else original();
 // Overlap the 1.2 mm cavity ceiling. Low connector ledges are preserved:
 // only the road body's section at Z=2 is extended down to the bed.
 linear_extrude(1.3)outline();
}}
module finished(){import(finished_file);}
if(mode=="original")original();
if(mode=="filled")filled();
if(mode=="check_added")difference(){finished();union(){original();linear_extrude(1.2002)outline();}}
if(mode=="check_removed")intersection(){difference(){original();finished();}linear_extrude(110)full_outline();}
if(mode=="check_removed_all")difference(){original();finished();}
if(mode=="check_footprint")linear_extrude(.1)union(){
 difference(){full_outline();projection(cut=true)translate([0,0,-.2])finished();}
 difference(){projection(cut=true)translate([0,0,-.2])finished();full_outline();}
}
