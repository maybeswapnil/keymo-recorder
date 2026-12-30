"""blender --background out/recorder.blend --python cad/render.py [-- view ...]    ->  out/*.png"""
import bpy, sys
from pathlib import Path
from mathutils import Vector
OUT = Path(bpy.data.filepath).parent
want = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
s = bpy.context.scene; cam = s.camera; cam.animation_data_clear()   # each view sets its own camera
try:                                        # Apple GPU when there is one
    pr = bpy.context.preferences.addons["cycles"].preferences
    pr.compute_device_type = "METAL"; pr.get_devices()
    for d in pr.devices: d.use = True
    s.cycles.device = "GPU"
except Exception as e:
    print("CPU render:", e)
s.cycles.samples = 64; s.render.resolution_x = s.render.resolution_y = 1100
under = bpy.data.objects.new("under", bpy.data.lights.new("under", "AREA"))
under.data.energy, under.data.size = .7, .4; s.collection.objects.link(under)
under.location = (.15, .15, -.5); under.rotation_euler = (3.14159, 0, 0)
inside = ("back_plate", "screws_back_m2x6", "back_pad", "backdrop")
VIEWS = {   # camera position, look-at, frame, hidden objects
    "hero": ((-.155, -.232, .28), (.030, .047, .004), 1, ()), "front": ((.030, .050, .40), (.030, .0501, 0), 1, ()),
    "ports": ((-.10, .34, .17), (.030, .052, .006), 1, ()),
    "output": ((.17, -.25, .11), (.040, .025, .006), 1, ()), "low": ((-.25, -.22, .10), (.030, .042, .006), 1, ()),
    "exploded": ((-.36, -.52, .39), (.032, .048, .082), 80, ()), "inside": ((.032, .049, -.40), (.032, .0491, 0), 1, inside)}
for name, (loc, at, frame, hide) in VIEWS.items():
    if want and name not in want: continue
    s.frame_set(frame); cam.location = loc
    cam.rotation_euler = {"front": (0, 0, 0), "inside": (3.14159, 0, 3.14159)}.get(name) or \
        (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    under.hide_render = name != "inside"
    for o in bpy.data.objects:
        if o.type == "MESH": o.hide_render = o.name in hide
    s.render.filepath = str(OUT / f"{name}.png"); bpy.ops.render.render(write_still=True)
