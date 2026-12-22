// Spheres vs. Cubes – chess pieces for two factions.
// White = sphere fleet (round ships with an equator ring), black = cube swarm (cube ships with panel seams).
// All pieces stand on z = 0, front faces +y. Printed upright without supports: every downward face is at most 45°.
include <config.scad>
use <helpers.scad>   // cr, chain, lathe, nut_pocket, round_base

// cone that touches a sphere (centre z0, radius r) exactly at 45°
function seat(r, z0) = [r * cos(45), z0 - r * sin(45)];

// ================= White: sphere fleet =================

// sphere ship: sphere (radius r, centre z) with an engine ring at the equator, underside of the ring 45°
module sphere_ship(r, z, ring = 1.6, nozzles = 12) {
    translate([0, 0, z]) sphere(r = r, $fn = 72);
    lathe([[r - 1, z - 0.6 - (ring + 1)], [r + ring, z - 0.6], [r + ring, z + 0.8], [r - 0.6, z + ring + 1.2]]);
    for (i = [0 : nozzles - 1]) rotate(i * 360 / nozzles) translate([r + ring - 0.3, 0, z + 0.1]) rotate([0, 90, 0]) cylinder(r = 0.55, h = 1, $fn = 12);
}
// landing leg: from the foot up and inwards to the sphere (grows inwards → no support needed)
module landing_leg(a, R0, z0, R1, z1, d = 2.2) rotate(a) hull() {
    translate([R0, 0, 3]) cylinder(d = d + 1.4, h = z0 + 0.8 - 3, $fn = 16);   // pad sits inside the foot
    translate([R1, 0, z1]) sphere(d = d, $fn = 16);
}

// Pawn: scout disc with a canopy on a short stand
module sphere_pawn() {
    R = R_pawn; zd = 22; rd = 11;
    round_base(R, nut_small);
    lathe(cr([[R - 5, base_h - 0.01], [4.4, 9.5], [3.2, 13], [3.0, zd - rd + 2.5]]));
    lathe([[3.0, zd - rd + 2.5], [rd, zd - 0.6], [rd, zd + 0.4], [4.2, zd + 3.4]]);         // disc: 45° below, flat cone above
    translate([0, 0, zd + 3.2]) scale([1, 1, 0.8]) sphere(r = 4.4, $fn = 48);                 // canopy
    for (i = [0 : 7]) rotate(i * 45 + 22.5) translate([rd - 1.6, 0, zd + 0.4]) cylinder(r = 0.7, h = 0.7, $fn = 10);   // position lights
}

// Rook: spaceport control tower with a ring of windows and a radar dish
module sphere_rook() {
    R = R_rook; zt = 30;
    round_base(R, nut_big);
    lathe(chain([cr([[R - 5, base_h - 0.01], [8.8, 9], [7.4, 14], [7.0, zt - 4]]),
                 [[7.0, zt - 4], [11.2, zt + 0.2], [11.2, zt + 5.2], [9.6, zt + 6.8], [6, zt + 7.4]]]));
    translate([0, 0, zt + 1.6]) difference() { cylinder(r = 11.5, h = 2.2, $fn = 72); cylinder(r = 10.6, h = 2.2, $fn = 72); for (i = [0 : 11]) rotate(i * 30) translate([0, -0.6, 0]) cube([12, 1.2, 2.2]); }
    translate([0, 0, zt + 7.2]) cylinder(r = 2.4, h = 2, $fn = 32);
    translate([0, 0, zt + 9]) cylinder(r1 = 1.2, r2 = 0.5, h = 5, $fn = 16);
    translate([0, 0, zt + 9.4]) lathe([[0.8, 0], [4.2, 3.4], [4.2, 3.8], [0.8, 1.0]]);           // small radar dish, underside 45°
}

// Knight: jump gate – an arch with an energy field (the knight jumps)
module sphere_knight() {
    R = R_knight;
    round_base(R, nut_big);
    translate([0, 0, base_h - 0.01]) lathe([[R - 5, 0], [R - 5.6, 1.6], [0, 1.6]]);
    translate([-11.5, -3.5, 4]) cube([23, 7, base_h + 1.6 - 4]);   // plinth under the gate, sits inside the foot
    translate([0, 0, base_h + 1.5]) {
        // two pillars and the arch (pointed inside, so the underside stays steeper than 45°)
        rotate([90, 0, 0]) linear_extrude(height = 6, center = true) difference() {
            union() { translate([-11, 0]) square([22, 26]); translate([0, 26]) scale([1, 0.7]) circle(r = 11, $fn = 64); }
            translate([0, 0]) polygon([[-6.5, 0], [6.5, 0], [6.5, 22], [0, 30], [-6.5, 22]]);
        }
        // energy field: thin plate inside the gate
        rotate([90, 0, 0]) linear_extrude(height = 1.2, center = true) polygon([[-6.6, 0], [6.6, 0], [6.6, 22], [0, 30.1], [-6.6, 22]]);
        // coils on the pillars (flat underneath: overhang only 1 mm)
        for (sx = [-1, 1], z = [6, 13, 20]) translate([sx * 8.75, 0, z]) rotate([90, 0, 0]) cylinder(r = 3.3, h = 7.4, center = true, $fn = 6);
        translate([0, 0, 33]) sphere(r = 2.2, $fn = 24);
    }
}

// Bishop: light cruiser (small sphere) on a slim stem with an antenna
module sphere_bishop() {
    R = R_bishop; r = 8.2; zc = 36;
    round_base(R, nut_big);
    lathe(cr([[R - 5, base_h - 0.01], [6.2, 10], [3.6, 16], [3.0, 21], [3.4, 25], seat(r, zc)]));
    sphere_ship(r, zc, ring = 1.2, nozzles = 10);
    translate([0, 0, zc + r - 0.6]) cylinder(r1 = 1.6, r2 = 0.2, h = 9, $fn = 16);
}

// Queen: battle cruiser with a crown of antennas
module sphere_queen() {
    R = R_queen; r = 11; zc = 42;
    round_base(R, nut_big);
    lathe(cr([[R - 5, base_h - 0.01], [7.0, 11], [4.6, 18], [4.4, 24], seat(r, zc)]));
    sphere_ship(r, zc, ring = 1.6, nozzles = 14);
    for (i = [0 : 5]) rotate(i * 60) translate([5.2, 0, zc + r * 0.8]) rotate([0, 18, 0]) cylinder(r1 = 1.1, r2 = 0.3, h = 6.5, $fn = 12);
    translate([0, 0, zc + r - 0.4]) sphere(r = 2, $fn = 24);
}

// King: flagship on four landing legs, pole dome with an antenna cross
module sphere_king() {
    R = R_king; r = 14; zc = 44;
    round_base(R, nut_big);
    lathe(cr([[R - 5, base_h - 0.01], [8.0, 12], [6.0, 20], seat(r, zc)]));
    sphere_ship(r, zc, ring = 2.0, nozzles = 16);
    for (i = [0 : 3]) landing_leg(i * 90 + 45, R - 3.5, base_h - 0.4, r * 0.62, zc - r * 0.72);
    translate([0, 0, zc + r - 1]) cylinder(r1 = 4, r2 = 2.4, h = 3, $fn = 32);                  // pole dome
    translate([0, 0, zc + r + 1.9]) cylinder(r = 0.9, h = 9, $fn = 16);
    translate([0, 0, zc + r + 7.5]) rotate([90, 0, 0]) rotate(45) cube([1.5, 1.5, 7], center = true);   // cross bar as a diamond: undersides 45°
}

// ================= Black: cube swarm =================

// octagonal stepped foot (different from the round white foot)
module oct_base(R, nut) difference() {
    rotate(22.5) union() {
        cylinder(r1 = R - 0.6 , r2 = R, h = 0.6, $fn = 8);
        translate([0, 0, 0.6]) cylinder(r = R, h = 2.4, $fn = 8);
        translate([0, 0, 3]) cylinder(r1 = R, r2 = R - 2.2, h = 2.2, $fn = 8);
        translate([0, 0, 5.2]) cylinder(r1 = R - 2.2, r2 = R - 4.2, h = 2, $fn = 8);
    }
    for (a = [0 : 45 : 315]) rotate(a) translate([R * 0.92 - 0.6, -0.4, 1.2]) cube([2, 0.8, 1.2]);   // notches
    nut_pocket(nut);
}
// box (edge s, bottom at z) on a 45° frustum down to width w0, panel seams 0.5 deep
module pbox(s, z, w0 = 4, sy = undef, seams = true) let(t = is_undef(sy) ? s : sy) difference() {
    hull() {
        translate([-s / 2, -t / 2, z]) cube([s, t, s]);
        translate([-w0 / 2, -w0 / 2, z - (min(s, t) - w0) / 2]) cube([w0, w0, 0.01]);
    }
    if (seams && s >= 8) {
        // horizontal seam all round (bevelled 45° on top, prints without support)
        translate([0, 0, z + s * 0.58]) difference() {
            translate([-s, -t, 0]) cube([2 * s, 2 * t, 0.7]);
            translate([-s / 2 + 0.5, -t / 2 + 0.5, -1]) cube([s - 1, t - 1, 3]);
        }
        // vertical seams, offset on each side (patchwork look)
        for (k = [0 : 3]) rotate(k * 90) let(d = (k % 2 ? s : t) / 2, x = (k % 2 ? 1 : -1) * s * 0.18)
            translate([x - 0.35, d - 0.5, z + 1]) cube([0.7, 2, s - 2]);
        // small hatches
        for (k = [0, 2]) rotate(k * 90) translate([-s * 0.3, t / 2 - 0.5, z + s * 0.22]) cube([s * 0.22, 2, s * 0.18]);
    }
}
// cube standing on its corner (space diagonal vertical), edge s, lowest corner at z – faces 35° from vertical
module corner_cube(s, z) translate([0, 0, z + s * sqrt(3) / 2]) rotate(a = 54.7356, v = [1, -1, 0]) cube(s, center = true);
// small boxes on top of a cube face
module greeble(s, z, seed) for (i = [0 : 5]) let(r = rands(-s / 2 + 1.5, s / 2 - 1.5, 2, seed + i), h = rands(0.6, 1.8, 1, seed + 10 + i)[0], w = rands(1.2, 3, 1, seed + 20 + i)[0])
    translate([r[0] - w / 2, r[1] - w / 2, z]) cube([w, w, h]);

// Pawn: small cube on its corner above a stem
module cube_pawn() {
    R = R_pawn;
    oct_base(R, nut_small);
    rotate(45) translate([0, 0, base_h - 0.01]) cylinder(r1 = 4.6, r2 = 3.2, h = 9, $fn = 4);
    corner_cube(11, 12.5);
    translate([0, 0, 12.5 + 11 * sqrt(3) - 0.8]) cylinder(r = 0.7, h = 4, $fn = 8);
}

// Rook: cube fortress on a column, four corner cubes as battlements
module cube_rook() {
    R = R_rook; zt = base_h + 14;
    oct_base(R, nut_big);
    pbox(13, base_h - 0.01, 13);
    pbox(19, zt, 11);
    for (sx = [-1, 1], sy = [-1, 1]) translate([sx * 6.5, sy * 6.5, 0]) pbox(6, zt + 18.98, 6, seams = false);
    translate([0, 0, zt + 18.98]) rotate(45) cylinder(r1 = 3.4, r2 = 1.2, h = 3, $fn = 4);     // sensor pyramid
}

// Knight: L-shaped stack of cubes (the L move) with a sensor head facing forward
module cube_knight() {
    R = R_knight;
    oct_base(R, nut_big);
    translate([0, -3, 0]) {
        pbox(12, base_h - 0.01, 12);
        pbox(12, base_h + 11.98, 12);
        pbox(12, base_h + 23.97, 12);
        hull() { translate([-6, 6, base_h + 26]) cube([12, 10, 10]); translate([-6, 5.99, base_h + 16]) cube([12, 0.01, 10]); }   // hook forward, underside 45°
        translate([-4, 15.9, base_h + 29]) cube([8, 1.2, 4]);                                   // sensor strip
    }
}

// Bishop: twisted stair of small cubes (the diagonal)
module cube_bishop() {
    R = R_bishop;
    oct_base(R, nut_big);
    rotate(45) translate([0, 0, base_h - 0.01]) cylinder(r1 = 6.6, r2 = 4.2, h = 6, $fn = 4);
    n = 5;   // steps
    for (i = [0 : n - 1]) rotate(i * 15) pbox(9 - i * 0.6, base_h + 5.9 + i * 6.9, 6 - i * 0.4);
    corner_cube(5.5, base_h + 5.9 + (n - 1) * 6.9 + (9 - (n - 1) * 0.6) - 2);
}

// Queen: large cube ship with side modules and small corner cubes
module cube_queen() {
    R = R_queen;
    oct_base(R, nut_big);
    rotate(45) translate([0, 0, base_h - 0.01]) cylinder(r1 = 8, r2 = 4.6, h = 16, $fn = 4);
    pbox(20, base_h + 18, 6);
    greeble(20, base_h + 37.99, 7);
    for (sx = [-1, 1], sy = [-1, 1]) translate([sx * 7, sy * 7, 0]) pbox(5, base_h + 37.99, 5);
    corner_cube(10, base_h + 35);
    for (a = [0, 90, 180, 270]) rotate(a) hull() { translate([10, -3, base_h + 26]) cube([3, 6, 6]); translate([9.99, -3, base_h + 23]) cube([0.01, 6, 9]); }   // side modules
}

// King: core – a dome of merged bubbles on a cube tower, cube on its corner as the tip
module cube_king() {
    R = R_king;
    oct_base(R, nut_big);
    pbox(14, base_h - 0.01, 14);
    pbox(18, base_h + 13.98, 10);
    zc = base_h + 40;   // bubbles: merged spheres, on a 45° cone below
    translate([0, 0, zc]) sphere(r = 11, $fn = 64);
    for (i = [0 : 5]) rotate(i * 60 + 15) translate([7.2, 0, zc + 2 + (i % 2) * 2.5]) sphere(r = 5.2 - (i % 2), $fn = 40);
    translate([0, 0, zc + 9]) sphere(r = 6, $fn = 40);
    corner_cube(8, zc + 12);
}

// a piece ready to print: name = pawn … king, side = "sphere" (white) or "cube" (black)
module sc_piece(name, side) difference() {
    sc_raw(name, side);
    nut_pocket(name == "pawn" ? nut_small : nut_big);   // weight pocket cut through the whole piece, not just the foot
}
module sc_raw(name, side) {
    if (side == "sphere") {
        if (name == "pawn") sphere_pawn(); if (name == "rook") sphere_rook(); if (name == "knight") sphere_knight();
        if (name == "bishop") sphere_bishop(); if (name == "queen") sphere_queen(); if (name == "king") sphere_king();
    } else {
        if (name == "pawn") cube_pawn(); if (name == "rook") cube_rook(); if (name == "knight") cube_knight();
        if (name == "bishop") cube_bishop(); if (name == "queen") cube_queen(); if (name == "king") cube_king();
    }
}
