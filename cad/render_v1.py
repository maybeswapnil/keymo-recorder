"""blender --background archive/v1/recorder.blend --python cad/render_v1.py [-- view ...]

Renders the archived first design with today's materials and lights -> archive/v1/*.png.
The archived .blend itself is not changed.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "cad"))
import look



def crisp_flats(mesh):
    """Hard edge wherever a level face meets a sloped one, so shallow dimples don't smear."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    for e in bm.edges:
        level = [abs(f.normal.z) > .9999 for f in e.link_faces]
        if any(level) and not all(level):
            e.smooth = False
    bm.to_mesh(mesh)
    bm.free()


want = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sc = bpy.context.scene
for o in [o for o in bpy.data.objects if o.type in ("LIGHT", "CAMERA")]:
    bpy.data.objects.remove(o)

M = look.materials()
printed = {"aluminium": M["alu"], "dark plastic": M["dark"], "orange": look.principled("orange plastic", (.85, .17, .02), 0, .45)}
swaps = {}
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    for slot in o.material_slots:
        m = slot.material
        if m.name not in swaps:
            swaps[m.name] = printed.get(m.name) or look.component_material(tuple(round(c, 3) for c in m.diffuse_color[:3]))
        slot.material = swaps[m.name]
    bpy.ops.object.select_all(action="DESELECT")
    if o.visible_get():
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(18))
        crisp_flats(o.data)

look.oled_panel(ROOT / "out" / "render" / "oled.png", (46.6, 90.69), (22.38, 5.58), 15.55)
cam = look.studio(sc, Vector((.035, .049, .006)))
cam.animation_data_clear()
studio = [o for o in bpy.data.collections["Studio"].objects if o is not cam]
under = bpy.data.objects.new("under", bpy.data.lights.new("under", "AREA"))
under.data.energy, under.data.size = .7, .4
under.location, under.rotation_euler = (.15, .15, -.5), (math.pi, 0, 0)
sc.collection.objects.link(under)

prefs = bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    sc.cycles.device = "GPU"
except TypeError as e:
    print("CPU render:", e)
sc.cycles.samples = 64
sc.render.resolution_x = sc.render.resolution_y = 1100

DROP = -.085            # v1's exploded view goes below the table, so the table moves down
VIEWS = {
    "hero": ((-.12, -.185, .28), (.035, .046, .004), 1, ()),
    "front": ((.035, .049, .36), (.035, .049, 0), 1, ()),
    "ports": ((.17, .30, .17), (.035, .052, .006), 1, ()),
    "exploded": ((-.33, -.44, .24), (.035, .049, -.006), 80, ()),
    "inside": ((.035, .049, -.36), (.035, .049, 0), 1, ("back_plate", "screws_back_m2x6", "backdrop")),
}
home = {o.name: o.location.z for o in studio}
for name, (loc, at, frame, hide) in VIEWS.items():
    if want and name not in want:
        continue
    sc.frame_set(frame)
    for o in studio:
        o.location.z = home[o.name] + (DROP if name == "exploded" else 0)
    cam.location = loc
    cam.rotation_euler = {"front": (0, 0, 0), "inside": (math.pi, 0, math.pi)}.get(name) or \
        (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    under.hide_render = name != "inside"
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = o.name in hide or (o.name == "oled_pixels" and name in ("exploded", "inside"))
    sc.render.filepath = str(ROOT / "archive" / "v1" / f"{name}.png")
    bpy.ops.render.render(write_still=True)
