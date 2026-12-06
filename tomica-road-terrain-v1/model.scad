// Units: mm. Original v5 end connectors are retained by intersection.
part = "gentle_hill";
$fn=64;
function rise(x,rolling=false) = x<=36 || x>=155 ? 0 :
    (rolling ? 1.5 : 4)*pow(sin((rolling?360:180)*(x-36)/119),2);
function cr(a) = a<=18 || a>=72 ? 0 : 1.5*pow(sin(180*(a-18)/54),2);
// Four vertices per section: bottom left/right, top left/right.
module sweep(points) {
    n=len(points);
    quads=concat(
      [[0,2,3,1]],
      [for(i=[0:n-2]) each [
        [4*i,4*i+1,4*i+5,4*i+4],
        [4*i+2,4*i+6,4*i+7,4*i+3],
        [4*i,4*i+4,4*i+6,4*i+2],
        [4*i+1,4*i+3,4*i+7,4*i+5]]],
      [[4*n-4,4*n-3,4*n-1,4*n-2]]);
    polyhedron(points=[for(p=points) each p],faces=[for(q=quads) each [[q[0],q[1],q[2]],[q[0],q[2],q[3]]]],convexity=10);
}
module straight_core(rolling=false) {
    sweep([for(i=[0:258]) let(x=31+129*i/258,z=2.4+rise(x,rolling))
      [[x,0,0],[x,112,0],[x,0,z],[x,112,z]]]);
}
module straight(rolling=false) {
    difference(){import("reference/straight.stl");translate([31.5,-10,-1])cube([128,132,20]);}
    straight_core(rolling);
    intersection(){
      translate([0,0,.4])straight_core(rolling);
      union(){
        for(y=[8,101])translate([31.5,y,0])cube([128,3,20]);
        for(x=[23.5,63.5,103.5,143.5])
          translate([max(x,31.5),54.5,0])cube([min(x+24,159.5)-max(x,31.5),3,20]);
      }
    }
}
function xy(r,a)=[136-r*cos(a),15.5+r*sin(a)];
module wedge(a=15,b=75){
    linear_extrude(30,center=true)polygon(concat([[136,15.5]],[for(t=[a:(b-a)/120:b])xy(200,t)]));
}
module arc_core(r0=24,r1=136,a=14.4,b=75.6,lift=0){
    steps=ceil(b-a);
    rings=ceil((r1-r0)/4);stride=2*(rings+1);
    points=[for(i=[0:steps])for(j=[0:rings])let(t=a+(b-a)*i/steps,p=xy(r0+(r1-r0)*j/rings,t))
      each [[p[0],p[1],0],[p[0],p[1],2.4+cr(t)+lift]]];
    quads=concat(
      [for(i=[0:steps-1])for(j=[0:rings-1])let(k=i*stride+2*j)each
        [[k,k+2,k+stride+2,k+stride],[k+1,k+stride+1,k+stride+3,k+3]]],
      [for(i=[0:steps-1])let(k=i*stride,h=k+2*rings)each
        [[k,k+stride,k+stride+1,k+1],[h,h+1,h+stride+1,h+stride]]],
      [for(j=[0:rings-1])let(k=2*j,h=steps*stride+k)each
        [[k,k+1,k+3,k+2],[h,h+2,h+3,h+1]]]);
    polyhedron(points=points,faces=[for(q=quads)each [[q[0],q[1],q[2]],[q[0],q[2],q[3]]]],convexity=10);
}
module curve(){
    difference(){import("reference/curve.stl");wedge();}
    arc_core();
    for(r=[32,125])arc_core(r,r+3,14.5,75.5,.4);
    // Continue the three original dash groups across the retained end zones.
    for(ab=[[14.5,31.191],[36.309,53.691],[58.809,75.5]])
      arc_core(78.5,81.5,ab[0],ab[1],.4);
}
if(part=="gentle_hill")straight();
if(part=="rolling_road")straight(true);
if(part=="hill_curve")curve();
