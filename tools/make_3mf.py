# Spheres vs. Cubes: builds Creality Print projects (K2 Plus, PETG, 0.4 nozzle) from stl/*.stl into 3mf/.
# Run after every export:  python tools/make_3mf.py
# Print settings are in OVERRIDES, the plates in PLATES.
import json, re, struct, uuid, zipfile
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape
import numpy as np

ROOT = Path(__file__).parent.parent
BED = 350.0

SET = {"pawn": 8, "rook": 2, "knight": 2, "bishop": 2, "queen": 1, "king": 1}
PLATES = {
    "1_test_all_pieces": {**{f"sphere_{p}": 1 for p in SET}, **{f"cube_{p}": 1 for p in SET}},   # every shape once
    "2_white_spheres":   {f"sphere_{p}": n for p, n in SET.items()},                            # 16 pieces, print in white
    "3_black_cubes":     {f"cube_{p}": n for p, n in SET.items()},                              # 16 pieces, print in black
}
# changes to the "0.20mm Standard" profile: finer layers for details, more infill for weight
OVERRIDES = {"fig": {"layer_height": "0.16", "wall_loops": "3", "sparse_infill_density": "25%", "sparse_infill_pattern": "gyroid"}}
SPACING = {"fig": (6.0, 11.0)}   # (edge, gap) on the plate
# values changed in the template, set back to standard
RESET = {
    "layer_height": "0.2",
    "enable_support": "0",
    "outer_wall_speed": ["200"],
    "support_threshold_angle": "30",
    "support_type": "normal(auto)",
}

MODEL_HEAD = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
              'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
              'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
              'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n')


def read_stl(path):
    raw = path.read_bytes()
    n = struct.unpack("<I", raw[80:84])[0] if len(raw) > 84 else 0
    if len(raw) == 84 + 50 * n:
        rec = np.frombuffer(raw, dtype=[("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")], offset=84)
        pts = rec["v"].reshape(-1, 3).astype(float)
    else:
        pts = np.array(re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", raw), dtype=float)
    verts, idx = np.unique(np.round(pts, 5), axis=0, return_inverse=True)
    tris = idx.reshape(-1, 3)
    tris = tris[(tris[:, 0] != tris[:, 1]) & (tris[:, 1] != tris[:, 2]) & (tris[:, 0] != tris[:, 2])]
    return verts, tris


def settings(kind):
    cfg = json.loads((ROOT / "tools/k2plus_petg_template.json").read_text(encoding="utf8"))
    cfg.update(RESET)
    cfg.update(OVERRIDES[kind])
    cfg["different_settings_to_system"][0] = ";".join(sorted(OVERRIDES[kind]))
    return cfg


def pack(items, edge, gap, front=False):
    """Bottom-left packing: items = [(name, w, d)], largest first. Returns [(name, x_centre, y_centre)]."""
    placed, result = [], []
    for name, w, d in sorted(items, key=lambda i: (-(i[2] // 10), -i[1], i[0])):
        xs = sorted({edge} | {x + pw + gap for x, _, pw, _ in placed})
        ys = sorted({edge} | {y + pd + gap for _, y, _, pd in placed})
        spot = next(((x, y) for y in ys for x in xs
                     if x + w <= BED - edge and y + d <= BED - edge
                     and all(x + w + gap <= px or px + pw + gap <= x or y + d + gap <= py or py + pd + gap <= y
                             for px, py, pw, pd in placed)), None)
        if spot is None:
            raise SystemExit(f"{name} does not fit on the plate")
        placed.append((spot[0], spot[1], w, d))
        result.append((name, spot[0] + w / 2, spot[1] + d / 2))
    # move the whole layout to the middle of the bed
    dx = (BED - max(x + w for x, _, w, _ in placed) - edge) / 2
    dy = 0 if front else (BED - max(y + d for _, y, _, d in placed) - edge) / 2
    return [(name, x + dx, y + dy) for name, x, y in result]


def build(plate, parts, kind):
    volumes = {part: [(part, 1)] for part in parts}   # object -> [(stl, extruder)]
    meshes, size = {}, {}
    for part, vols in volumes.items():
        loaded = [read_stl(ROOT / "stl" / f"{stl}.stl") for stl, _ in vols]
        low, high = loaded[0][0].min(0), loaded[0][0].max(0)
        meshes[part] = [(verts - (low + high) / 2, tris) for verts, tris in loaded]
        size[part] = high - low

    items = [(part, *size[part][:2]) for part, count in parts.items() for _ in range(count)]
    positions = pack(items, *SPACING[kind])

    ids, next_id = {}, 1   # per object: mesh ids of its parts, then the object id
    for part, vols in volumes.items():
        ids[part] = (list(range(next_id, next_id + len(vols))), next_id + len(vols))
        next_id += len(vols) + 1
    today = date.today().isoformat()
    out_dir = ROOT / "3mf"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / f"{plate}.3mf"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
                   '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
                   ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
                   ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
                   ' <Default Extension="png" ContentType="image/png"/>\n'
                   ' <Default Extension="gcode" ContentType="text/x.gcode"/>\n</Types>\n')
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?>\n'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                   ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" '
                   'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n')

        objects, rels = [], []
        for k, part in enumerate(parts, 1):
            mesh_ids, obj_id = ids[part]
            mesh = [MODEL_HEAD, ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n']
            for mid, (verts, tris) in zip(mesh_ids, meshes[part]):
                mesh.append(f'  <object id="{mid}" p:UUID="{uuid.uuid4()}" type="model">\n   <mesh>\n    <vertices>\n')
                mesh += [f'     <vertex x="{x:.6f}" y="{y:.6f}" z="{zz:.6f}"/>\n' for x, y, zz in verts]
                mesh.append("    </vertices>\n    <triangles>\n")
                mesh += [f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a, b, c in tris]
                mesh.append("    </triangles>\n   </mesh>\n  </object>\n")
            mesh.append(" </resources>\n <build/>\n</model>\n")
            z.writestr(f"3D/Objects/object_{k}.model", "".join(mesh))
            rels.append(f' <Relationship Target="/3D/Objects/object_{k}.model" Id="rel-{k}" '
                        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n')
            objects.append(f'  <object id="{obj_id}" p:UUID="{uuid.uuid4()}" type="model">\n   <components>\n'
                           + "".join(f'    <component p:path="/3D/Objects/object_{k}.model" objectid="{mid}" '
                                     f'p:UUID="{uuid.uuid4()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n' for mid in mesh_ids)
                           + '   </components>\n  </object>\n')
        z.writestr("3D/_rels/3dmodel.model.rels", '<?xml version="1.0" encoding="UTF-8"?>\n'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                   + "".join(rels) + "</Relationships>\n")

        build_items, instances, assemble, counter = [], [], [], {}
        for name, x, y in positions:
            inst = counter[name] = counter.get(name, -1) + 1
            h = size[name][2] / 2
            tf = f"1 0 0 0 1 0 0 0 1 {x:.4f} {y:.4f} {h:.4f}"
            build_items.append(f'  <item objectid="{ids[name][1]}" p:UUID="{uuid.uuid4()}" transform="{tf}" printable="1"/>\n')
            instances.append(f'    <model_instance>\n      <metadata key="object_id" value="{ids[name][1]}"/>\n'
                             f'      <metadata key="instance_id" value="{inst}"/>\n'
                             f'      <metadata key="identify_id" value="{100 + len(instances)}"/>\n    </model_instance>\n')
            assemble.append(f'   <assemble_item object_id="{ids[name][1]}" instance_id="{inst}" transform="{tf}" offset="0 0 0" />\n')

        z.writestr("3D/3dmodel.model", MODEL_HEAD
                   + ' <metadata name="Application">Creality_Print V7.3.0.6157 Release</metadata>\n'
                   + ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
                   + f' <metadata name="CreationDate">{today}</metadata>\n'
                   + f' <metadata name="ModificationDate">{today}</metadata>\n'
                   + f' <metadata name="Title">{escape(plate)}</metadata>\n'
                   + ' <resources>\n' + "".join(objects) + ' </resources>\n'
                   + f' <build p:UUID="{uuid.uuid4()}">\n' + "".join(build_items) + ' </build>\n</model>\n')

        conf = ['<?xml version="1.0" encoding="UTF-8"?>\n<config>\n']
        for part, vols in volumes.items():
            mesh_ids, obj_id = ids[part]
            conf.append(f'  <object id="{obj_id}">\n    <metadata key="name" value="{part}.stl"/>\n'
                        '    <metadata key="extruder" value="1"/>\n')
            for mid, (stl, extruder) in zip(mesh_ids, vols):
                conf.append(f'    <part id="{mid}" subtype="normal_part">\n'
                            f'      <metadata key="name" value="{stl}.stl"/>\n'
                            '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
                            f'      <metadata key="extruder" value="{extruder}"/>\n'
                            '    </part>\n')
            conf.append('  </object>\n')
        conf.append('  <plate>\n    <metadata key="plater_id" value="1"/>\n'
                    f'    <metadata key="plater_name" value="{escape(plate)}"/>\n'
                    '    <metadata key="locked" value="false"/>\n')
        conf += instances
        conf.append('  </plate>\n  <assemble>\n')
        conf += assemble
        conf.append('  </assemble>\n</config>\n')
        z.writestr("Metadata/model_settings.config", "".join(conf))
        z.writestr("Metadata/project_settings.config", json.dumps(settings(kind), indent=4, ensure_ascii=False))
        z.writestr("Metadata/creality.config", '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n'
                   '    <metadata key="Company" value="Creality"/>\n'
                   '    <metadata key="Application" value="Creality_Print"/>\n'
                   '    <metadata key="AppVersion" value="7.3.0.6157"/>\n'
                   '    <metadata key="AppStage" value="Release"/>\n'
                   '    <metadata key="FileVersion" value="1.0"/>\n'
                   '    <metadata key="FileType" value="Undefined"/>\n'
                   '    <metadata key="ProfileVersion" value="V3.31.0"/>\n'
                   f'    <metadata key="CreationDate" value="{today}"/>\n</config>\n')
    print(f"{out.relative_to(ROOT)}: {sum(parts.values())} pieces")


if __name__ == "__main__":
    for plate, parts in PLATES.items():
        build(plate, parts, "fig")
