# Checks every STL in stl/: size, closed mesh, connected parts, overhangs > 45° (ignoring faces on the bed).
# Usage: python tools/check_stl.py [glob]
import struct, sys
from pathlib import Path
import numpy as np

def load(p):
    raw = p.read_bytes()
    n = struct.unpack("<I", raw[80:84])[0]
    if len(raw) == 84 + 50 * n:
        rec = np.frombuffer(raw, dtype=[("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")], offset=84)
        return rec["v"].reshape(-1, 3, 3).astype(float)
    import re
    pts = np.array(re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", raw), dtype=float)
    return pts.reshape(-1, 3, 3)

for p in sorted((Path(__file__).parent.parent / "stl").glob(sys.argv[1] if len(sys.argv) > 1 else "*.stl")):
    t = load(p)
    lo, hi = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)
    # closed: every edge used exactly twice
    v, idx = np.unique(np.round(t.reshape(-1, 3), 6), axis=0, return_inverse=True)
    f = idx.reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]   # drop degenerate triangles
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
    _, cnt = np.unique(e, axis=0, return_counts=True)
    open_edges = int((cnt != 2).sum())
    # connected parts (union-find over the triangles): more than 1 = loose part or a closed void
    par = np.arange(len(v))
    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    for a, b in np.concatenate([f[:, [0, 1]], f[:, [1, 2]]]):
        ra, rb = find(a), find(b)
        if ra != rb: par[ra] = rb
    shells = len({find(x) for x in np.unique(f)})
    nrm = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    area = np.linalg.norm(nrm, axis=1) / 2
    nz = nrm[:, 2] / np.maximum(np.linalg.norm(nrm, axis=1), 1e-12)
    zc = t[:, :, 2].mean(1)
    bad = (nz < -0.72) & (zc > lo[2] + 0.05)
    flat = bad & (nz < -0.99)   # horizontal: bridge or the roof of a pocket
    steep = bad & ~flat
    zs = np.round(zc[steep]).astype(int)
    hist = {int(z): round(float(area[steep][zs == z].sum()), 1) for z in np.unique(zs)}
    big = {z: a for z, a in hist.items() if a >= 1.0}
    print(f"{p.stem:16s} {hi[0]-lo[0]:6.1f} x {hi[1]-lo[1]:6.1f} x {hi[2]-lo[2]:5.1f}  open={open_edges:3d}  "
          f"parts={shells}{' !!' if shells > 1 else ''}  flat={area[flat].sum():6.1f} mm2  steep={area[steep].sum():5.1f} mm2  by z: {big}")
