# Renders the pieces with Blender (Cycles) into docs/.
# Usage: blender -b -P tools/render.py -- [scene ...]   scenes: lineup, white, black, duel (default: all)
import math, os, sys
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
NAMES = ["pawn", "rook", "knight", "bishop", "queen", "king"]
S = 0.01   # 1 mm = 1 cm in the scene
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SCENES = args or ["lineup", "white", "black", "duel"]


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            if any(d.type == kind for d in prefs.devices):
                for d in prefs.devices:
                    d.use = d.type == kind
                sc.cycles.device = "GPU"
                break
        except TypeError:
            pass
    sc.cycles.samples = int(os.environ.get("SAMPLES", 64))
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.render.resolution_percentage = int(os.environ.get("PERCENT", 100))
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    world = bpy.data.worlds.new("World")
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.025, 0.035, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.4
    return sc


def material(name, colour, rough, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*colour, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Coat Weight"].default_value = coat
    return m


def backdrop(colour=(0.022, 0.026, 0.034)):
    """Curved studio sweep: floor that bends up into a back wall."""
    bpy.ops.mesh.primitive_plane_add(size=1)
    ob = bpy.context.object
    me = ob.data
    import bmesh
    bm = bmesh.new()
    w, steps = 12.0, 24
    # floor from y=+6 to y=-2, then a quarter circle (radius 2) up into the wall, wall up to z=8
    pts = [(6.0, 0.0), (-2.0, 0.0)]
    r = 2.0
    for i in range(1, steps + 1):
        a = i / steps * math.pi / 2
        pts.append((-2.0 - r * math.sin(a), r - r * math.cos(a)))
    pts.append((-4.0, 8.0))
    left = [bm.verts.new((-w / 2, y, z)) for y, z in pts]
    right = [bm.verts.new((w / 2, y, z)) for y, z in pts]
    for i in range(len(pts) - 1):
        bm.faces.new((left[i], right[i], right[i + 1], left[i + 1]))
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    ob.data.materials.append(material("Backdrop", colour, 0.8))
    return ob


def area(name, loc, target, size, energy, colour=(1, 1, 1)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    l = bpy.context.object
    l.name = name
    l.data.size = size
    l.data.energy = energy
    l.data.color = colour
    l.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return l


def lights():
    area("Key", (-2.8, 3.2, 3.0), (0, 0, 0.3), 1.6, 380, (1.0, 0.95, 0.88))
    area("Fill", (3.2, 2.8, 1.2), (0, 0, 0.3), 3.0, 45, (0.8, 0.88, 1.0))
    area("Rim", (2.0, -2.2, 2.2), (0, 0, 0.4), 1.2, 520, (0.7, 0.82, 1.0))
    area("Rim2", (-2.2, -2.0, 1.8), (0, 0, 0.4), 1.2, 300, (1.0, 0.85, 0.7))
    area("Top", (0, 0.5, 4.0), (0, 0, 0), 4.0, 35)


def piece(side, name, x, y, mat, rot=0.0):
    path = ROOT / "stl" / f"{side}_{name}.stl"
    bpy.ops.wm.stl_import(filepath=str(path))
    ob = bpy.context.object
    ob.scale = (S, S, S)
    ob.location = (x, y, 0)
    ob.rotation_euler = (0, 0, math.radians(rot))
    ob.data.materials.append(mat)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))   # cube edges (45°/90°) stay sharp
    return ob


def camera(loc, target, lens=70, dof=None):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    if dof:
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = (Vector(target) - Vector(loc)).length
        cam.data.dof.aperture_fstop = dof
    bpy.context.scene.camera = cam


def render(name):
    sc = bpy.context.scene
    sc.render.filepath = str(ROOT / "docs" / f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print("rendered", sc.render.filepath)


WHITE = (0.86, 0.84, 0.80)
BLACK = (0.022, 0.022, 0.026)

for scene in SCENES:
    reset()
    backdrop()
    lights()
    white = material("White PETG", WHITE, 0.32, 0.15)
    black = material("Black PETG", BLACK, 0.28, 0.25)
    if scene == "lineup":   # both factions: white in front, black behind
        for i, n in enumerate(NAMES):
            piece("sphere", n, (2.5 - i) * 0.46 - 0.12, 0.42, white)
            piece("cube", n, (2.5 - i) * 0.46 + 0.12, -0.42, black, rot=-70 if n == "knight" else 20)
        camera((0.0, 5.4, 2.3), (0, 0, 0.25), lens=55, dof=9)
    elif scene in ("white", "black"):
        side, mat = ("sphere", white) if scene == "white" else ("cube", black)
        for i, n in enumerate(NAMES):
            piece(side, n, (2.5 - i) * 0.42, 0, mat, rot=(-70 if n == "knight" and side == "cube" else 20))
        camera((0.0, 4.4, 1.1), (0, 0, 0.3), lens=62, dof=9)
    elif scene == "duel":   # kings and queens face off, knights and pawns around them
        for n, x, y in [("king", -0.55, 0.15), ("queen", -0.95, 0.45), ("knight", -0.25, 0.65), ("pawn", -0.05, 1.0), ("pawn", -0.55, 0.95), ("bishop", -1.25, 0.05)]:
            piece("sphere", n, x, y, white, rot=-35)
        for n, x, y in [("king", 0.55, -0.15), ("queen", 0.95, 0.15), ("knight", 0.3, 0.3), ("pawn", 0.25, 0.75), ("pawn", 0.75, 0.6), ("bishop", 1.3, -0.3)]:
            piece("cube", n, x, y, black, rot=125 if n == "knight" else 35)
        camera((0.0, 4.6, 1.3), (0, 0.2, 0.3), lens=55, dof=5)
    render(scene)
