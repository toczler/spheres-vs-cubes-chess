// Spheres vs. Cubes – all dimensions in mm. After a change: export_stl, then python tools/make_3mf.py

$fn = 96;            // resolution of turned parts

// --- pieces: the foot radius sets the size (fits squares of 38 mm and larger) ---
base_h = 7;          // height of the foot
R_pawn   = 12.5;     // foot radius (diameter 25)
R_rook   = 14.5;
R_knight = 14.5;
R_bishop = 14.5;
R_queen  = 15.0;
R_king   = 16.0;

// --- weight: hex pocket underneath for a nut (glue it in, felt pad on top) ---
weights = true;
nut_big   = [13.3, 6.8];   // M8 nut (13 mm across flats, 6.5 high) + clearance: rook, knight, bishop, queen, king
nut_small = [10.3, 5.2];   // M6 nut (10 mm across flats, 5 high) + clearance: pawn
