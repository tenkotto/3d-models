// Japanese real-product references are documented in REFERENCES.md.
// Millimetres. Nominal 1:64; minimum printable details are deliberately enlarged.
part="cone";
$fn=40;
font_jp="Hiragino Sans:style=W8";
module rr(w,d,r=.5){hull()for(x=[r,w-r],y=[r,d-r])translate([x,y])circle(r=r);}
module slab(w,d,h,r=.5){linear_extrude(h)rr(w,d,r);}
module foot(gap=.4){difference(){
 slab(10,14,4,1.5);
 translate([5-(4+gap)/2,7-(3+gap)/2,1])cube([4+gap,3+gap,3.1]);
 translate([5,7,3.6])linear_extrude(.5,scale=[1.16,1.20])square([4+gap,3+gap],center=true);
}}
module cone(){slab(6,6,.8,.55);translate([3,3,.7])cylinder(h=10.3,r1=2.45,r2=.65);}
module rod(a,b,t=1.2){hull()for(p=[a,b])translate(p)cube([t,t,t]);}
module barrier_front(){multmatrix([[1,0,0,0],[0,.284,-1,.5],[0,1,0,0],[0,0,0,1]])children();}
module barrier(){
 for(x=[0,17.6]){
  for(y=[0,6.6])translate([x,y,0])cube([1.4,1.4,1]);
  rod([x,.1,.4],[x,3.3,11.6],1.4);
  rod([x,6.5,.4],[x,3.3,11.6],1.4);
 }
 translate([0,3.3,11.6])cube([19,1.4,1.4]);
 rod([.2,.8,2],[17.4,.8,2],1.2);
 rod([.2,5.8,2],[17.4,5.8,2],1.2);
 barrier_front()translate([1,8,-.85])cube([17,3.7,.85]);
 barrier_front()translate([0,0,-.02])linear_extrude(.27)intersection(){
  translate([1.3,8.3])square([16.4,3.1]);
  union()for(x=[-3:4:19])polygon([[x,8.3],[x+1.6,8.3],[x+4.7,11.4],[x+3.1,11.4]]);
 }
 barrier_front()translate([9.5,9.85,-.01])linear_extrude(.56)
 text("安全＋第一",size=2.05,font=font_jp,halign="center",valign="center",spacing=.92);
}
module worker_icon(){
 translate([0,1.1])circle(r=.42);
 hull(){translate([0,.55])circle(r=.35);translate([-.45,-.2])circle(r=.35);}
 for(p=[[-.9,-1.2],[.45,-1.2]])hull(){translate([-.35,-.15])circle(r=.24);translate(p)circle(r=.24);}
 hull(){translate([0,.4])circle(r=.18);translate([.95,-.15])circle(r=.18);}
 polygon([[.7,.1],[.95,.1],[1.5,-1.25],[1.2,-1.25]]);
 polygon([[.95,-1.25],[1.65,-1.25],[1.5,-1.6]]);
}
module sign(kind="work",blank=false){
 chars=kind=="work" ? ["工","事","中"] : ["通","行","止"];
 linear_extrude(3)union(){
  // Keep the broad shoulder 0.1 mm above the 3 mm socket insertion zone.
  translate([0,3.1])rr(10.2,21.9,.4);
  translate([3.1,0])square([4,4]);
 }
 if(!blank)translate([0,0,2.99])linear_extrude(.41){
  difference(){translate([.6,3.6])square([9,20.8]);translate([.95,3.95])square([8.3,20.1]);}
  translate([.65,4.6])square([8.9,.35]);
  for(i=[0:2])translate([5.1,16.0-i*4.2])
   text(chars[i],size=3.0,font=font_jp,halign="center",valign="center");
  if(kind=="work"){
   translate([5.1,21])difference(){rotate(45)square([4.1,4.1],center=true);rotate(45)square([3.55,3.55],center=true);}
   translate([5.1,21.1])worker_icon();
  }else{
   translate([5.1,21]){
    difference(){circle(r=2.5);circle(r=1.95);}
    for(a=[-32,32])rotate(a)square([4.5,.55],center=true);
   }
  }
 }
}
module arrow_flat(left=false){
 if(left)translate([14.1,0])mirror([1,0])arrow_flat(false);
 else polygon([[2,3.1],[8.5,3.1],[8.5,1.3],[12.5,3.8],[8.5,6.3],[8.5,4.5],[2,4.5]]);
}
module arrow(left=false){
 difference(){
  multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
   linear_extrude(14.1)polygon([[.4,0],[5.6,0],[2.3,7.6],[.4,7.6]]);
  translate([6.1,.3,6.65])cube([1.9,3,.5]);
 }
 translate([0,.41,0])rotate([90,0,0])linear_extrude(.41)arrow_flat(left);
}
module signal(kind="stop"){
 linear_extrude(3)union(){
  translate([3.5,0])square([4,22]);
  translate([1.3,18])rr(8.4,15,.55);
 }
 for(y=[23.2,29])translate([5.5,y,2.99])cylinder(h=.61,r=2.35);
 translate([0,0,3.59])linear_extrude(.41){
  translate([5.5,29])for(a=[-45,45])rotate(a)square([3.2,.65],center=true);
  translate([5.5,23.2])polygon([[-.4,-1.5],[.4,-1.5],[.4,.2],[1.3,.2],[0,1.6],[-1.3,.2],[-.4,.2]]);
 }
 translate([2.3,18.5,2.99])cube([6.4,2,.41]);
 multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
  linear_extrude(11)polygon([[5.5,2.8],[5.5,9],[14,3.5],[14,2.8]]);
 for(y=[6.3:1.5:13])translate([.5,y,9-(y-5.5)*5.5/8.5-.08])cube([10,.18,.25]);
 for(x=[.5:2.5:10.5])hull(){
  translate([x,5.9,8.65])cube([.18,.2,.2]);
  translate([x,13.6,3.67])cube([.18,.2,.2]);
 }
}
module road_plate(){difference(){
 hull(){slab(47.625,23.8125,.4,.4);translate([1,1,0])slab(45.625,21.8125,1,.4);}
 for(x=[2,45.625])translate([x,11.90625,-.1])cylinder(h=1.2,r=.7);
}}
module generator(){
 difference(){
  hull(){slab(8,4.6,1.2,.6);translate([.3,.2,1])slab(7.4,4.2,4.2,1);}
  translate([-.1,.9,1.5])cube([.55,2.8,2.5]);
  for(y=[1:.65:3.6])translate([7.5,y,1.4])cube([.6,.25,2.6]);
 }
 translate([1.8,1.6,5])difference(){
  cube([4.4,1.4,1.7]);
  translate([0,1.5,0])rotate([90,0,0])linear_extrude(1.6)
    polygon([[1,.15],[3.4,.15],[3.4,.65],[2.2,1.05],[1,.65]]);
 }
 translate([6.5,2.3,5.05])cylinder(h=.45,r=.6);
}
module tray(){
 difference(){slab(160,119.2,25.2,3);translate([2,2,2.4])slab(156,115.2,24,1);}
 for(y=[29.3,58.6,87.9])translate([2,y,2.3])cube([156,2,19.7]);
 translate([79,2,2.3])cube([2,115.2,19.7]);
}
module test_stem(){translate([2,0,0])cube([4,14,3]);translate([0,10,0])slab(8,8,3,1);}
if(part=="cone")cone();
else if(part=="foot")foot();
else if(part=="foot_tight")foot(.25);
else if(part=="foot_loose")foot(.6);
else if(part=="test_stem")test_stem();
else if(part=="barrier")barrier();
else if(part=="sign_work")sign("work");
else if(part=="sign_closed")sign("closed");
else if(part=="sign_blank")sign("work",true);
else if(part=="arrow_left")arrow(true);
else if(part=="arrow_right")arrow(false);
else if(part=="signal_stop")signal("stop");
else if(part=="signal_go")signal("go");
else if(part=="road_plate")road_plate();
else if(part=="generator")generator();
else if(part=="storage_tray")tray();
else assert(false,"Unknown part");
