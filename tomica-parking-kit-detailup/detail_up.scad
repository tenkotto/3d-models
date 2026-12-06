// Tomica Parking Kit Detail-Up Pack (1/64)
// All exported parts are oriented for support-free FDM printing.
// Select with: openscad -D 'part="guardrail"' -o guardrail.stl detail_up.scad

$fn = 36;
part = "plate";

font_name = "sans:style=Bold";

module rounded_box_2d(size=[10,10], r=1) {
    offset(r=r) offset(delta=-r) square(size);
}

module relief_text(txt, size=4, h=0.6) {
    linear_extrude(h)
        text(txt, size=size, font=font_name,
             halign="center", valign="center", spacing=0.95);
}

// 72 mm module: 4.6 m in 1:1 scale. Glue behind the existing parapet.
// Printed flat; rotate 90 degrees around X for installation.
module guardrail() {
    union() {
        // posts
        for (x=[0,24,48,70.4]) translate([x,0,0]) cube([1.6,15,1.6]);
        // top and middle rails
        translate([0,13.4,0]) cube([72,1.6,1.6]);
        translate([0,7.4,0]) cube([72,1.4,1.6]);
        // toe board / glue datum
        translate([0,0,0]) cube([72,2.4,1.6]);
    }
}

// Eight modules cover the full 288 mm open edge on two levels.
module guardrail_8x() {
    for (row=[0:3]) for (col=[0:1])
        translate([col*76,row*19,0]) guardrail();
}

// Four compact wall lights with a small cable/conduit feature.
module wall_light_one() {
    union() {
        // One tapered housing avoids coplanar seams while reading as a lens.
        hull() {
            linear_extrude(0.1) rounded_box_2d([8,5],0.8);
            translate([1.0,0.8,1.95]) cube([6,3.4,0.05]);
        }
        // Slight overlap avoids a coplanar-only union at the housing edge.
        translate([3.4,4.6,0]) cube([1.2,4.4,0.9]);
    }
}

module wall_lights() {
    for (x=[0,12]) for (y=[0,14]) translate([x,y,0]) wall_light_one();
}

// Wall-mounted CCTV camera, side-profile style, two per set.
module cctv_one() {
    union() {
        // mounting plate and arm
        cube([3,9,2.0]);
        hull() {
            translate([2,3.7,0]) cube([1,1.6,2.0]);
            translate([5,5.5,0]) cylinder(h=2.0,d=2.4);
        }
        // camera housing and sun shield
        translate([4.7,3.2,0]) linear_extrude(2.0)
            polygon([[0,0],[8,1],[8,5],[1,6]]);
        translate([4.2,8.5,0]) cube([9.5,1.0,2.0]);
        // lens boss
        translate([12.0,5.4,0]) cylinder(h=2.6,d=2.6);
    }
}

module cctv_pair() {
    cctv_one();
    translate([0,14,0]) cctv_one();
}

// 640 mm class convex traffic mirrors, two per set.
module mirror_one() {
    union() {
        translate([6,14,0]) cylinder(h=1.6,d=10);
        translate([6,14,1.6]) cylinder(h=0.6,d=8.2);
        translate([5.2,3,0]) cube([1.6,8,1.6]);
        translate([2,0,0]) cube([8,3,1.6]);
    }
}

module convex_mirror_pair() {
    mirror_one();
    translate([16,0,0]) mirror_one();
}

// Entry ticket machine with raised display, button and ticket slot.
module ticket_machine() {
    union() {
        linear_extrude(4.8) rounded_box_2d([11,26],1.2);
        translate([1.7,15.2,4.8]) cube([7.6,6.2,0.8]);
        translate([2.4,12.0,4.8]) cube([6.2,1.0,0.8]);
        translate([2.0,8.2,4.8]) cube([4.8,1.2,0.8]);
        translate([8.0,8.8,4.8]) cylinder(h=0.8,d=1.8);
        translate([1.2,1.2,4.8]) cube([8.6,4.6,0.5]);
    }
}

// EV charging point. Cable is represented by a printable raised loop.
module ev_charger_one() {
    union() {
        linear_extrude(4.6) rounded_box_2d([11,25],1.2);
        translate([2.0,16.0,4.6]) cube([7,5.4,0.7]);
        translate([3.6,12.6,4.6]) cylinder(h=0.8,d=3.2);
        translate([7.0,6.0,4.6])
            linear_extrude(0.7)
                difference() {
                    circle(d=6.4);
                    circle(d=4.0);
                    translate([-4,-4]) square([4,8]);
                }
        translate([1.2,1.0,4.6]) cube([8.6,2.0,0.5]);
    }
}

module ev_charger_pair() {
    ev_charger_one();
    translate([15,0,0]) ev_charger_one();
}

// Fire equipment cabinets for wall mounting.
module fire_cabinet_one() {
    union() {
        linear_extrude(2.4) rounded_box_2d([14,19],0.8);
        translate([1.2,1.2,2.4])
            linear_extrude(0.5)
                difference() {
                    square([11.6,16.6]);
                    translate([0.8,0.8]) square([10,15]);
                }
        translate([11.1,8.8,2.4]) cylinder(h=0.7,d=1.2);
        translate([7,9.5,2.4]) relief_text("F",5.2,0.7);
    }
}

module fire_cabinet_pair() {
    fire_cabinet_one();
    translate([18,0,0]) fire_cabinet_one();
}

// Linear drainage grate; grooves are wide enough for a 0.4 mm nozzle.
module drain_grate() {
    difference() {
        linear_extrude(1.2) rounded_box_2d([48,6],0.6);
        for (x=[2:2.3:46]) translate([x,1,-0.1]) cube([0.7,4,0.8]);
    }
}

// Eight removable-looking bollards on individual bases.
module bollards() {
    for (x=[0:6:42]) {
        translate([x,0,0]) cube([4,4,1.0]);
        translate([x+2,2,1.0]) cylinder(h=10,d=2.4);
        translate([x+2,2,9.2]) cylinder(h=1.8,d1=2.8,d2=2.0);
    }
}

// Face-up signs: 1F / 2F / RF and one-way arrows.
module sign_plate(label, w=18, h=11, text_size=5.2) {
    linear_extrude(1.2) rounded_box_2d([w,h],0.8);
    translate([w/2,h/2,1.2]) relief_text(label,text_size,0.6);
}

module arrow_plate() {
    linear_extrude(1.2) rounded_box_2d([22,11],0.8);
    translate([3.2,4.5,1.2]) cube([10,2,0.6]);
    translate([12.0,2.0,1.2])
        linear_extrude(0.6) polygon([[0,0],[7,3.5],[0,7]]);
}

module signs() {
    sign_plate("1F");
    translate([22,0,0]) sign_plate("2F");
    translate([44,0,0]) sign_plate("RF");
    translate([0,15,0]) arrow_plate();
    translate([48,26,0]) rotate([0,0,180]) arrow_plate();
}

// Thin overlay for the existing 68 mm gantry bar.
// Recesses form a hazard-stripe painting guide.
module gantry_stripe_overlay() {
    difference() {
        cube([66,5,0.8]);
        for (x=[-5:10:65])
            translate([x,-2,0.4]) rotate([0,0,45]) cube([4,13,0.5]);
    }
}

// A compact sample/printing plate of the most useful accessories.
module plate() {
    translate([0,0,0]) guardrail();
    translate([0,20,0]) guardrail();
    translate([0,41,0]) drain_grate();
    translate([0,51,0]) gantry_stripe_overlay();
    translate([0,62,0]) signs();
    translate([78,0,0]) wall_lights();
    translate([108,0,0]) cctv_pair();
    translate([78,34,0]) convex_mirror_pair();
    translate([78,60,0]) fire_cabinet_pair();
    translate([116,44,0]) ticket_machine();
    translate([132,44,0]) ev_charger_pair();
    translate([78,88,0]) bollards();
}

if (part == "guardrail") guardrail();
else if (part == "guardrail_8x") guardrail_8x();
else if (part == "wall_lights") wall_lights();
else if (part == "cctv_pair") cctv_pair();
else if (part == "convex_mirror_pair") convex_mirror_pair();
else if (part == "ticket_machine") ticket_machine();
else if (part == "ev_charger_pair") ev_charger_pair();
else if (part == "fire_cabinet_pair") fire_cabinet_pair();
else if (part == "drain_grate") drain_grate();
else if (part == "bollards") bollards();
else if (part == "signs") signs();
else if (part == "gantry_stripe_overlay") gantry_stripe_overlay();
else plate();
