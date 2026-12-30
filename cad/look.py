"""Materials, studio lights, backdrop and camera for the Blender scene. Units: metres."""
import math
import bpy
from mathutils import Vector

MM = 0.001


def principled(name, color, metal=0.0, rough=0.5, **inputs):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*color, 1)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    for k, v in inputs.items():
        b.inputs[k.replace("_", " ")].default_value = v
    return m


def grain(m, scale, height_mm, rough=None, voronoi=False, edge_mm=0.0):
    """Surface texture as bump, optional roughness variation and softened edges."""
    t = m.node_tree
    b = t.nodes["Principled BSDF"]
    co = t.nodes.new("ShaderNodeTexCoord")
    tex = t.nodes.new("ShaderNodeTexVoronoi" if voronoi else "ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = scale
    t.links.new(co.outputs["Object"], tex.inputs["Vector"])
    bump = t.nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = height_mm * MM
    bump.inputs["Strength"].default_value = 1.0
    t.links.new(tex.outputs["Distance" if voronoi else 0], bump.inputs["Height"])
    if edge_mm:
        bev = t.nodes.new("ShaderNodeBevel")
        bev.samples = 6
        bev.inputs["Radius"].default_value = edge_mm * MM
        t.links.new(bev.outputs["Normal"], bump.inputs["Normal"])
    t.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    if rough:
        big = t.nodes.new("ShaderNodeTexNoise")
        big.inputs["Scale"].default_value = 60
        big.inputs["Detail"].default_value = 4
        rng = t.nodes.new("ShaderNodeMapRange")
        rng.inputs["To Min"].default_value, rng.inputs["To Max"].default_value = rough
        t.links.new(co.outputs["Object"], big.inputs["Vector"])
        t.links.new(big.outputs[0], rng.inputs["Value"])
        t.links.new(rng.outputs["Result"], b.inputs["Roughness"])
    return m


def materials():
    alu = grain(principled("aluminium, bead blasted", (.74, .74, .75), 1), 7000, .006, (.36, .44), edge_mm=.12)
    turned = principled("aluminium, turned", (.80, .80, .81), 1, .20, Anisotropic=.85)
    t = turned.node_tree
    tan = t.nodes.new("ShaderNodeTangent")
    tan.direction_type, tan.axis = "RADIAL", "Z"
    t.links.new(tan.outputs[0], t.nodes["Principled BSDF"].inputs["Tangent"])
    dark = grain(principled("black nylon", (.018, .018, .02), 0, .55), 5000, .01)
    leather = grain(principled("orange leather", (.78, .13, .012), 0, .52, Coat_Weight=.15, Coat_Roughness=.4),
                    1500, .06, voronoi=True)
    glass = principled("black glass", (.003, .003, .004), 0, .04, Coat_Weight=1, Coat_Roughness=.02)
    return dict(alu=alu, turned=turned, dark=dark, leather=leather, glass=glass)


def component_material(c):
    """Pick a believable material from a component's CAD colour."""
    name = "part %.2f %.2f %.2f" % c
    lum, spread = sum(c) / 3, max(c) - min(c)
    if c in ((.8, .6, .2), (.72, .52, .18)):
        return principled(name + " brass", (.86, .62, .24), 1, .24)
    if spread < .06 and .4 < lum < .9:
        return principled(name + " steel", (.68, .68, .69), 1, .26)
    if c in ((.03, .03, .04), (.02, .10, .30)):
        return principled(name + " solder mask", c, 0, .32, Coat_Weight=.5, Coat_Roughness=.12)
    if lum < .06:
        return principled(name + " moulded", c, 0, .42)
    return principled(name, c, 0, .45)


def oled_panel(png, center, size, z):
    """Emissive plane showing the real 128x32 pixel content just above the glass."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(center[0] * MM, center[1] * MM, z * MM))
    o = bpy.context.object
    o.name = "oled_pixels"
    o.scale = (size[0] * MM, size[1] * MM, 1)
    m = bpy.data.materials.new("oled pixels")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    img = t.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(str(png))
    img.image.pack()
    img.interpolation = "Closest"
    em, tr = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeBsdfTransparent")
    em.inputs[0].default_value, em.inputs[1].default_value = (.80, .92, 1, 1), 2.2
    mix, out = t.nodes.new("ShaderNodeMixShader"), t.nodes.new("ShaderNodeOutputMaterial")
    t.links.new(img.outputs[0], mix.inputs[0])
    t.links.new(tr.outputs[0], mix.inputs[1])
    t.links.new(em.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs[0])
    o.data.materials.append(m)
    return o


def studio(sc, target):
    col = bpy.data.collections.new("Studio")
    sc.collection.children.link(col)

    def aim(o, loc, at=target):
        o.location = loc
        o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

    def softbox(name, loc, w, h, watts, color=(1, 1, 1)):
        l = bpy.data.lights.new(name, "AREA")
        l.shape, l.size, l.size_y, l.energy, l.color = "RECTANGLE", w, h, watts, color
        o = bpy.data.objects.new(name, l)
        col.objects.link(o)
        aim(o, loc)
        return o
    overhead = softbox("overhead softbox", (.10, .26, .75), .50, .30, 1.5)
    softbox("key softbox", (-.42, .30, .34), .20, .34, 2.4, (1, .965, .92))
    rim = softbox("rim strip", (.40, .34, .16), .05, .50, .60, (.92, .96, 1))
    softbox("front fill", (.18, -.55, .30), .40, .25, .22)

    # seamless paper sweep
    pts = [(-.9, 0)] + [(.45 + .25 * math.sin(a), .25 - .25 * math.cos(a)) for a in [i * math.pi / 32 for i in range(17)]] + [(.70, 1.2)]
    verts = [(x, y, z) for y, z in pts for x in (-1.4, 1.4)]
    me = bpy.data.meshes.new("backdrop")
    me.from_pydata(verts, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)])
    for p in me.polygons:
        p.use_smooth = True
    bd = bpy.data.objects.new("backdrop", me)
    bd.location = (target[0], 0, -.85 * MM)
    me.materials.append(grain(principled("studio paper", (.86, .85, .83), 0, .85), 1800, .015))
    col.objects.link(bd)
    # no hot spot on the paper, no softbox mirrored in the black glass
    for light, o in ((rim, bd), (overhead, bpy.data.objects.get("screen_lens"))):
        if o is None:                       # v1 has no black glass
            continue
        skip = bpy.data.collections.new(light.name + " skips")
        skip.objects.link(o)
        light.light_linking.receiver_collection = skip
        skip.collection_objects[0].light_linking.link_state = "EXCLUDE"

    w = sc.world = bpy.data.worlds.new("studio")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value, bg.inputs[1].default_value = (.78, .82, .88, 1), .22

    cam = bpy.data.cameras.new("camera")
    cam.lens, cam.clip_start, cam.clip_end = 85, .01, 20
    co = bpy.data.objects.new("camera", cam)
    col.objects.link(co)
    sc.camera = co
    for frame, loc, at in ((20, (-.155, -.232, .28), (.030, .047, .004)), (80, (-.36, -.52, .39), (.032, .048, .082))):
        aim(co, loc, at)
        co.keyframe_insert("location", frame=frame)
        co.keyframe_insert("rotation_euler", frame=frame)
    aim(co, (-.155, -.232, .28), (.030, .047, .004))

    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = 128, True
    sc.cycles.preview_samples = 32
    sc.render.resolution_x = sc.render.resolution_y = 1600
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - High Contrast"
    return co


def viewports(co, target):
    """Open in Material Preview using these lights, looking through the studio camera angle."""
    for scr in bpy.data.screens:
        for a in scr.areas:
            if a.type != "VIEW_3D":
                continue
            s = a.spaces[0]
            s.shading.type = "MATERIAL"
            s.shading.use_scene_lights = s.shading.use_scene_world = True
            s.clip_start = .0005
            s.overlay.show_extras = s.overlay.show_floor = s.overlay.show_cursor = False
            s.overlay.show_axis_x = s.overlay.show_axis_y = False
            s.region_3d.view_perspective = "PERSP"
            s.region_3d.view_location = target
            s.region_3d.view_distance = .33
            s.region_3d.view_rotation = co.rotation_euler.to_quaternion()
