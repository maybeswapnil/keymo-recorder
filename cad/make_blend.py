"""blender --background --factory-startup --python cad/make_blend.py   ->  out/recorder.blend"""
import bpy, json, math, sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import look, params as P
OUT = Path(__file__).resolve().parent.parent / "out"
MM = 0.001
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = "METRIC"; sc.unit_settings.length_unit = "MILLIMETERS"

M = look.materials()
alu, dark, polished, leather = M["alu"], M["dark"], M["turned"], M["leather"]
PRINTED = dict(top_shell=alu, back_plate=alu, reel=alu, reel_deck=dark, hub=polished, key_rec=alu, key_play=alu,
               key_stop=alu, btn_minus=alu, btn_plus=alu, btn_memo=alu, btn_user_1=alu, btn_user_2=alu, btn_mode=alu,
               rocker=alu, rocker_mount=alu, knob=alu, back_pad=leather)
# exploded view: millimetres each object travels (x, y, z)
lift = dict(back_pad=-85, back_plate=-62, screws_back_m2x6=-78, battery_503040=-40, pro_micro=-40, xiao_sense=-40,
            encoder_as5600=-40, jack_1=-40, jack_2=-40, jack_3=-40, jack_out=-40, screws_board_m2x5=-24, key_board=-14,
            switches_face=-14, side_board_right=-40, side_board_mode=-40, side_board_rocker=-40, screws_deck_m2x5=-6,
            screws_keys_m2x4=-4, reel_deck=8, inserts_m2=30, oled_ssd1306=26, bearing_6700zz=40, top_shell=48,
            screen_lens=66, reel=76, hub=88, btn_plus=36, btn_minus=36)
lift |= {k: 66 for k in ("key_rec", "key_play", "key_stop")} | {"magnet_6x2.5": 64}
lift |= dict(btn_memo=(-14, 0, 48), btn_user_1=(-14, 0, 48), btn_user_2=(-14, 0, 48), btn_mode=(12, 0, 48),
             rocker=(-26, 0, 48), rocker_pin_2x16=(-18, 0, 74), rocker_mount=(-10, 0, 48), screws_rocker_m2x5=(10, 0, 48),
             knob=(0, 26, 48), knob_encoder_ec11=(0, -14, 48))
HARDWARE = ("bearing", "magnet", "inserts", "screws", "rocker_pin")
cols = {}
for n in ("Printed parts", "Electronics", "Hardware", "Upgrade option - XIAO"):
    cols[n] = bpy.data.collections.new(n); sc.collection.children.link(cols[n])
groups = {n: [(f"{n}.stl", m)] for n, m in PRINTED.items()}
mats = {}
for e in json.loads((OUT / "render" / "index.json").read_text()):
    c = tuple(e["color"])
    if c not in mats:
        mats[c] = look.component_material(c)
    groups.setdefault(e["part"], []).append((e["file"], M["glass"] if e["part"] == "screen_lens" else mats[c]))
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
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(18))
    for c in list(o.users_collection): c.objects.unlink(o)
    cols["Printed parts" if n in PRINTED else "Upgrade option - XIAO" if n == "xiao_sense"
         else "Hardware" if n.startswith(HARDWARE) else "Electronics"].objects.link(o)
    if n == "paint": continue               # placed below, split per part
    move = lift.get(n, 0); move = Vector(move if isinstance(move, tuple) else (0, 0, move)) * MM
    move.z += .087                          # everything rises, so nothing explodes through the table
    home = o.location.copy()                # timeline: 1-20 assembled, 80 exploded
    o.keyframe_insert("location", frame=20)
    o.location = home + move; o.keyframe_insert("location", frame=80)
    o.location = home
# paint rides on the part it is printed on
bpy.context.view_layer.update()
paint = bpy.data.objects["paint"]; bpy.ops.object.select_all(action="DESELECT")
paint.select_set(True); bpy.context.view_layer.objects.active = paint
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.separate(type="LOOSE"); bpy.ops.object.mode_set(mode="OBJECT")
cx, cy = 34.0, 57.4
hosts = {}
for o in [o for o in bpy.context.selected_objects if o.type == "MESH"]:
    c = sum((o.matrix_world @ Vector(v) for v in o.bound_box), Vector()) / 8 / MM
    host = "reel" if (c.x - cx) ** 2 + (c.y - cy) ** 2 < 31 ** 2 else "top_shell" if c.y > 24 or c.x > 51 else \
        ("key_rec", "key_play", "key_stop")[min(2, int(c.x // 17))]
    hosts.setdefault(host, []).append(o)
for host, objs in hosts.items():
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.object; o.name = f"paint_{host}"
    for c in list(o.users_collection): c.objects.unlink(o)
    cols["Printed parts"].objects.link(o)
    w = o.matrix_world.copy(); o.parent = bpy.data.objects[host]
    o.matrix_parent_inverse = bpy.data.objects[host].matrix_world.inverted(); o.matrix_world = w
cols["Upgrade option - XIAO"].hide_viewport = cols["Upgrade option - XIAO"].hide_render = True
o = look.oled_panel(OUT / "render" / "oled.png", P.OLED_ACTIVE, (22.38, 5.58), P.T + .02)
for c in list(o.users_collection): c.objects.unlink(o)
cols["Electronics"].objects.link(o)
bpy.context.view_layer.update()
host = bpy.data.objects["screen_lens"]; w = o.matrix_world.copy()
o.parent = host; o.matrix_parent_inverse = host.matrix_world.inverted(); o.matrix_world = w
sc.frame_start, sc.frame_end = 1, 100
target = Vector((.032, .048, .006))
look.viewports(look.studio(sc, target), target)
sc.frame_set(1)
bpy.ops.object.select_all(action="DESELECT")
d = bpy.data.objects["top_shell"].dimensions
print("CHECK top_shell mm", [round(v / MM, 2) for v in d], "objects", len(bpy.data.objects), "screens", len(bpy.data.screens))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "recorder.blend"), compress=True)
