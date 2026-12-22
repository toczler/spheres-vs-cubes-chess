# Exports all 12 pieces to .\stl\ (needs a recent OpenSCAD with the Manifold backend, e.g. a 2025+ nightly).
# Usage: $env:OPENSCAD = "C:\path\to\openscad.com"; .\export_stl.ps1
$openscad = if ($env:OPENSCAD) { $env:OPENSCAD } else { "openscad.com" }
$out = Join-Path $PSScriptRoot "stl"
New-Item -ItemType Directory -Force $out | Out-Null
foreach ($side in "sphere", "cube") {
    foreach ($p in "pawn", "rook", "knight", "bishop", "queen", "king") {
        $name = "${side}_$p"
        Write-Host "-> $name"
        & $openscad --backend=manifold -o (Join-Path $out "$name.stl") -D ('part=\"{0}\"' -f $name) (Join-Path $PSScriptRoot "cad\print.scad")
    }
}
