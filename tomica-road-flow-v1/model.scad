// Millimetres. 15-degree eased modules; two modules make each requested road.
include <path_data.scad>
part="bend_left_15";
function signed_row(i,sgn)=[path[i][0],sgn*path[i][1],sgn*path[i][2]];
function pose(s,sgn)=let(i=s/step,a=floor(i),b=min(a+1,len(path)-1),t=i-a)
 (1-t)*signed_row(a,sgn)+t*signed_row(b,sgn);
function offset(s,d,sgn)=let(p=pose(s,sgn)) [p[0]-d*sin(p[2]),p[1]+d*cos(p[2])];
module strip(a,b,d0,d1,sgn,h){
 n=ceil((b-a)/.5);
 linear_extrude(h)polygon(concat(
   [for(i=[0:n])offset(a+(b-a)*i/n,d0,sgn)],
   [for(i=[n:-1:0])offset(a+(b-a)*i/n,d1,sgn)]));
}
module source(){import("reference/straight.stl");}
module first_end(){translate([-15.5,-56,0])intersection(){source();translate([-1,-1,-1])cube([40.5,114,10]);}}
module last_end(sgn){
 p=pose(160,sgn);
 translate([p[0],p[1],0])rotate([0,0,p[2]])translate([-175.5,-56,0])
 intersection(){source();translate([151.5,-1,-1])cube([48,114,10]);}
}
module road(sgn){
 first_end();last_end(sgn);
 strip(23.5,136.5,-56,56,sgn,2.4);
 translate([0,0,2.3]){
   for(d=[-48,45])strip(23.5,136.5,d,d+3,sgn,.5);
   for(a=[8,48,88,128])strip(max(a,23.5),min(a+24,136.5),-1.5,1.5,sgn,.5);
 }
}
module assembled(s_bend=false){
 road(1);
 p=pose(160,1);
 translate([p[0],p[1],0])rotate([0,0,15])road(s_bend?-1:1);
}
if(part=="bend_left_15")road(1);
if(part=="bend_right_15")road(-1);
if(part=="curve_30_view_only")assembled();
if(part=="s_bend_view_only")assembled(true);
