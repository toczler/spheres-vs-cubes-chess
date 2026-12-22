// Spheres vs. Cubes – one piece in print orientation (upright).
// Call: openscad -D 'part="sphere_king"' -o sphere_king.stl print.scad
// White: sphere_pawn, sphere_rook, sphere_knight, sphere_bishop, sphere_queen, sphere_king
// Black: cube_pawn,   cube_rook,   cube_knight,   cube_bishop,   cube_queen,   cube_king
include <config.scad>   // sets $fn for the whole piece
use <spheres_cubes.scad>

part = "sphere_king";

function after(t, n) = chr([for (i = [n : len(t) - 1]) ord(t[i])]);
if (len(part) > 7 && part[0] == "s") sc_piece(after(part, 7), "sphere");
if (len(part) > 5 && part[0] == "c") sc_piece(after(part, 5), "cube");
