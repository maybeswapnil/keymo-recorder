"""blender --background out/recorder.blend --python cad/render.py    ->  out/*.png"""
import bpy
from pathlib import Path
from mathutils import Vector
OUT = Path(bpy.data.filepath).parent
s = bpy.context.scene; cam = s.camera; mid = Vector((.035, .049, .009))
s.render.engine = "CYCLES"; s.cycles.samples = 24; s.cycles.use_denoising = True
s.render.resolution_x = s.render.resolution_y = 900
s.world.node_tree.nodes["Background"].inputs[1].default_value = .9
lamp = bpy.data.objects.new("under", bpy.data.lights.new("under", "AREA")); lamp.data.energy = .25; lamp.data.size = .1
s.collection.objects.link(lamp); lamp.location = (.1, .1, -.2)
lamp.rotation_euler = (mid - lamp.location).to_track_quat("-Z", "Y").to_euler()
for name, d, scale, frame, hide in (
        ("front", (0, 0, .4), .115, 1, ()), ("hero", (-.15, -.23, .26), .135, 1, ()),
        ("ports", (.15, .26, .15), .135, 1, ()), ("exploded", (-.21, -.26, .16), .24, 80, ()),
        ("inside", (0, 0, -.4), .115, 1, ("back_plate", "screws_back_m2x6"))):
    s.frame_set(frame); cam.location = mid + Vector(d); cam.data.ortho_scale = scale
    cam.rotation_euler = {"front": (0, 0, 0), "inside": (3.14159, 0, 3.14159)}.get(name) or (-Vector(d)).to_track_quat("-Z", "Y").to_euler()
    lamp.hide_render = name != "inside"
    for o in bpy.data.objects:
        if o.type == "MESH": o.hide_render = o.name in hide
    s.render.filepath = str(OUT / f"{name}.png"); bpy.ops.render.render(write_still=True)
