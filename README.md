# Spheres vs. Cubes – 3D-printable chess set

A sci-fi chess set where the two sides are two different factions, not just two colours:
the **sphere fleet** (white) with round ships on round feet, and the **cube swarm** (black) built from blocks on octagonal feet.
Designed in OpenSCAD, prints upright without supports.

*Deutsch: [README.de.md](README.de.md)*

![Both factions](docs/lineup.png)

## The pieces

| Piece | White: sphere fleet | Black: cube swarm |
|---|---|---|
| King | flagship on four landing legs, antenna cross | cluster of bubbles on a cube tower, cube on its corner as the tip |
| Queen | battle cruiser with a crown of antennas | large cube ship with side modules and corner cubes |
| Bishop | light cruiser on a slim stem | twisted stair of cubes (the diagonal) |
| Knight | jump gate (the knight jumps) | L-shaped stack of cubes (the L move) |
| Rook | spaceport tower with radar dish | cube fortress with corner battlements |
| Pawn | scout disc with canopy | small cube standing on its corner |

![Sphere fleet](docs/white.png)
![Cube swarm](docs/black.png)
![Face-off](docs/duel.png)

Heights (mm): white king 69, queen 57, bishop 53, rook 44, knight 44, pawn 29; black 73, 59, 55, 46, 43, 35.
Foot diameter 25–33 mm: fits any board with squares of 38 mm or more.

## Printed

Both sets printed on a Creality K2 Plus in PETG, each as one plate of 16 pieces (timelapse from the printer camera):

| White: sphere fleet | Black: cube swarm |
|---|---|
| ![White set printing](docs/print_white.webp) | ![Black set printing](docs/print_black.webp) |

## Printing

Ready-made STLs are in [`stl/`](stl/). Print upright, no supports, PETG or PLA.
Suggested: 0.16 mm layers, 3 walls, 25 % gyroid infill.

| File | Content | Time / filament (K2 Plus, PETG) |
|---|---|---|
| `3mf/1_test_all_pieces.3mf` | every shape once – print this first | about 4 h 15 min, 87 g |
| `3mf/2_white_spheres.3mf` | 16 white pieces | about 3 h 55 min, 86 g |
| `3mf/3_black_cubes.3mf` | 16 black pieces | about 4 h 30 min, 88 g |

The 3MF files are Creality Print projects for the Creality K2 Plus (0.4 mm nozzle, PETG). For other printers, use the STLs.

**Weights:** every piece has a hex pocket underneath for a nut (M8; pawns M6). Glue the nut in and put a felt pad over it.
Without weights: set `weights = false` in `cad/config.scad`.

Details worth checking after the test print: the thin antennas on the white queen, the landing legs on the white king,
and the cubes standing on their corners.

## Changing the models

Needs a recent OpenSCAD with the Manifold backend (2025 or newer nightly; exports take seconds).

| Path | Content |
|---|---|
| `cad/config.scad` | sizes, nut pockets |
| `cad/spheres_cubes.scad` | all 12 pieces: `sc_piece(name, "sphere" / "cube")` |
| `cad/helpers.scad` | curves, turned parts, round foot, nut pocket |
| `cad/print.scad` | one part for export (`part = "sphere_king"`, `"cube_pawn"`, …) |
| `export_stl.sh` / `export_stl.ps1` | exports all pieces to `stl/` (set `OPENSCAD` to your OpenSCAD) |
| `tools/check_stl.py` | checks closed mesh, parts per piece and overhangs > 45° |
| `tools/make_3mf.py` | builds the Creality Print projects in `3mf/` |
| `tools/render.py` | Blender render of the images in `docs/` (`blender -b -P tools/render.py`) |

After a change: export, `python tools/check_stl.py` (every piece `open=0 parts=1`), `python tools/make_3mf.py`.

## Licence

MIT, see [LICENSE](LICENSE). Original design, not affiliated with any book, film or game series.
