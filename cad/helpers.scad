// Shared helpers: curves, turned parts, the round foot and the weight pocket.
include <config.scad>

// Catmull-Rom curve through all points
function _crp(p0, p1, p2, p3, t) =
    0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t);
function cr(P, n = 8) = let(m = len(P), Q = concat([2 * P[0] - P[1]], P, [2 * P[m - 1] - P[m - 2]]))
    concat([for (i = [0 : m - 2]) for (k = [0 : n - 1]) _crp(Q[i], Q[i + 1], Q[i + 2], Q[i + 3], k / n)], [P[m - 1]]);
// join curve segments (shared end points only once)
function chain(segs) = concat(segs[0], [for (s = [1 : len(segs) - 1]) for (i = [1 : len(segs[s]) - 1]) segs[s][i]]);

// turned part from a profile [r, z] (bottom to top, without points on the axis)
module lathe(pts) rotate_extrude() polygon(concat([[0, pts[0][1]]], pts, [[0, pts[len(pts) - 1][1]]]));

// round foot profile: chamfer, bead, ring, transition; ends at [R-5, base_h]
function foot(R) = [
    [[R - 0.5, 0], [R, 0.5], [R, 2.0]],
    cr([[R, 2.0], [R - 0.5, 3.0], [R - 1.8, 3.6]]),
    cr([[R - 1.8, 3.6], [R - 2.0, 4.2], [R - 1.6, 4.9], [R - 2.0, 5.6], [R - 2.8, 5.9]]),
    cr([[R - 2.8, 5.9], [R - 4.2, 6.6], [R - 5, base_h]])
];

// hex pocket for a nut, open at the bottom
module nut_pocket(nut) if (weights) translate([0, 0, -1]) cylinder(d = nut[0] / cos(30), h = nut[1] + 1, $fn = 6);

// round foot with a thin "orbit" groove (white side)
module round_base(R, nut) difference() {
    lathe(chain(foot(R)));
    translate([0, 0, 1.2]) difference() { cylinder(r = R + 1, h = 0.6); cylinder(r = R - 0.45, h = 0.6); }
    nut_pocket(nut);
}
