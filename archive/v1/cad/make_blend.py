"""blender --background --factory-startup --python cad/make_blend.py   ->  out/recorder.blend"""
import bpy, json, math
from pathlib import Path
from mathutils import Vector
OUT = Path(__file__).resolve().parent.parent / "out"
MM = 0.001
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = "METRIC"; sc.unit_settings.length_unit = "MILLIMETERS"

def mat(name, col, metal=0.0, rough=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.diffuse_color = (*col, 1)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    return m
alu = mat("aluminium", (.62, .62, .63), .85, .42); dark = mat("dark plastic", (.04, .04, .045))
glass = mat("oled glass", (.005, .005, .008), 0, .08); pcb = mat("pcb", (.02, .12, .22))
bat = mat("battery", (.55, .55, .58), .5, .4); orange = mat("orange", (.9, .16, .01)); steel = mat("steel", (.5, .5, .5), 1, .25)
PRINTED = dict(top_shell=alu, back_plate=alu, reel=alu, reel_deck=dark, key_rec=alu, key_play=alu, key_stop=alu,
               memo_button=orange)
lift = dict(back_plate=-62, screws_back_m2x6=-80, battery_503040=-38, pro_micro=-38, xiao_sense=-38, encoder_as5600=-38,
            jack_pj320a=-38, switch_memo=-38, screws_keys_m2x5=-24, key_board=-14, switch_rec=-14, switch_play=-14,
            switch_stop=-14, screws_deck_m2x5=-6, reel_deck=9, oled_ssd1306=14, bearing_6700zz=34, magnet_6x2=0,
            key_rec=26, key_play=26, key_stop=26, inserts_m2=36, top_shell=48, memo_button=48, reel=78)
lift["magnet_6x2.5"] = 58
HARDWARE = ("bearing", "magnet", "inserts", "screws")
cols = {}
for n in ("Printed parts", "Electronics", "Hardware", "Upgrade option - XIAO"):
    cols[n] = bpy.data.collections.new(n); sc.collection.children.link(cols[n])
groups = {n: [(f"{n}.stl", m)] for n, m in PRINTED.items()}
mats = {}
for e in json.loads((OUT / "render" / "index.json").read_text()):
    c = tuple(e["color"])
    if c not in mats:
        metal = c in ((.62, .62, .64), (.8, .6, .2), (.72, .52, .18)) or (max(c) - min(c) < .02 and .5 < c[0] < .82)
        mats[c] = mat("rgb %.2f %.2f %.2f" % c, c, .9 if metal else 0, .3 if metal else .45)
    groups.setdefault(e["part"], []).append((e["file"], mats[c]))
for n, files in groups.items():
    objs = []
    for f, m in files:
        bpy.ops.wm.stl_import(filepath=str(OUT / "render" / f), global_scale=MM); o = bpy.context.object
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        o.data.materials.append(m); objs.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.object; o.name = o.data.name = n
    bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
    for c in list(o.users_collection): c.objects.unlink(o)
    cols["Printed parts" if n in PRINTED else "Upgrade option - XIAO" if n == "xiao_sense"
         else "Hardware" if n.startswith(HARDWARE) else "Electronics"].objects.link(o)
    z = o.location.z                       # timeline: 1-20 assembled, 80 exploded
    o.keyframe_insert("location", index=2, frame=20)
    o.location.z = z + lift.get(n, 0) * MM; o.keyframe_insert("location", index=2, frame=80)
cols["Upgrade option - XIAO"].hide_viewport = cols["Upgrade option - XIAO"].hide_render = True
sc.frame_start, sc.frame_end = 1, 100; sc.frame_set(1)
c = Vector((.035, .049, .009))
def aim(o, d):
    sc.collection.objects.link(o); o.location = c + Vector(d)
    o.rotation_euler = (-Vector(d)).to_track_quat("-Z", "Y").to_euler()
for name, d, e in (("key light", (-.14, .12, .19), .3), ("fill light", (.17, -.06, .12), .1)):
    l = bpy.data.lights.new(name, "AREA"); l.energy = e; l.size = .08; aim(bpy.data.objects.new(name, l), d)
cam = bpy.data.cameras.new("camera"); cam.type = "ORTHO"; cam.ortho_scale = .24; cam.clip_start = .001
aim(bpy.data.objects.new("camera", cam), (-.15, -.23, .26)); sc.camera = bpy.data.objects["camera"]
w = sc.world = bpy.data.worlds.new("studio"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.85, .86, .88, 1)
# open ready to look at: material colours, framed on the recorder
for scr in bpy.data.screens:
    for a in scr.areas:
        if a.type == "VIEW_3D":
            s = a.spaces[0]; s.shading.type = "MATERIAL"; s.clip_start = .0005; s.overlay.grid_scale = .01
            s.region_3d.view_location = c; s.region_3d.view_distance = .28
            s.region_3d.view_rotation = bpy.data.objects["camera"].rotation_euler.to_quaternion()
d = bpy.data.objects["top_shell"].dimensions
print("CHECK top_shell mm", [round(v / MM, 2) for v in d], "objects", len(bpy.data.objects), "screens", len(bpy.data.screens))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "recorder.blend"), compress=True)
