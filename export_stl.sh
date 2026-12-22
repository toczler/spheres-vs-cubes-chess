#!/bin/bash
# Exports all 12 pieces to ./stl/ (needs a recent OpenSCAD with the Manifold backend, e.g. a 2025+ nightly).
# Usage: OPENSCAD=/path/to/openscad bash export_stl.sh
cd "$(dirname "$0")"
N="${OPENSCAD:-openscad}"
mkdir -p stl
for side in sphere cube; do
  for p in pawn rook knight bishop queen king; do
    echo "-> ${side}_$p"
    "$N" --backend=manifold -o "stl/${side}_$p.stl" -D "part=\"${side}_$p\"" cad/print.scad 2>&1 | grep -E "WARNING|ERROR" || true
  done
done
