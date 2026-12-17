"""Monitor close-ups (reference shots at 20-21 s): a clean set built straight-on, measured from the reference frame.

Frame (reference, 0-1 of the 9:16 frame): screen fills the width (sides just cropped), screen y 0.32-0.68; dark top
bezel; thin neck + flat dark base y 0.73-0.82; small straight keyboard bottom-left of centre (top edge y 0.835,
x 0.25-0.54); book stack yellow / red / blue at the right edge (y 0.70-0.78); low-poly cone lamp shade top-left
(x 0.07-0.36, y 0.10-0.27) with its opening toward the lower right and the bulb glowing; near-black wall; warm
orange-brown desk with a pool of light in front of the stand.

The set sits far from the room (ORIGIN) so nothing else is in shot; it is keyed visible only in the screen cameras.
Coordinates below are set-local: x = camera right, y = away from the camera (screen plane at y = 0), z = up (desk = 0).
"""
import math
import bmesh
from mathutils import Vector, Matrix

ORIGIN = Vector((40.0, 0.0, 0.0))
SCREEN_W = 0.62
SCREEN_H = SCREEN_W * 1000 / 1770      # page texture drawn at the monitor's true shape
SCREEN_Z = 0.28                        # screen centre above the desk
FILL = 1.06                            # screen width / frame width (edges just cropped, reference)
LENS = 50.0
PUSH = 1.04                            # gentle push-in through each cut (reference)
GLOW = 1.3                             # screen brighter in its close-ups (reference: clean white page)
CAMS = ("Cam_ScreenCU", "Cam_ScreenCU2", "Cam_ScreenCU3")
WIDE_CAMS = ("Cam_Wide", "Cam_EndWide")   # wides: the monitor reads as a bright lit white page (reference)
WIDE_GLOW = 2.1


def _mat(bpy, name, col, rough=0.6, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m


def _emit(bpy, name, col, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*col, 1); e.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0])
    return m


def _box(bm, x0, x1, y0, y1, z0, z1, mi, bevel=0.0):
    out = bmesh.ops.create_cube(bm, size=1.0)
    vs = out["verts"]
    bmesh.ops.transform(bm, matrix=Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
                        @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)), verts=vs)
    vset = set(vs)
    for f in {f for v in vset for f in v.link_faces}:
        f.material_index = mi
    if bevel:
        r = bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.verts[0] in vset and e.verts[1] in vset],
                            offset=bevel, segments=1, affect="EDGES")
        for f in r["faces"]:
            f.material_index = mi


def _obj(bpy, name, bm, mats):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = False
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.location = ORIGIN
    return ob


def _light(bpy, name, kind, energy, col, loc, aim=None, size=0.1):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = col
    if kind == "AREA":
        ld.size = size
    else:
        ld.shadow_soft_size = size
    ob = bpy.data.objects.new(name, ld); bpy.context.scene.collection.objects.link(ob)
    ob.location = ORIGIN + Vector(loc)
    if aim is not None:
        ob.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


def _vignette(bpy, src):
    """the monitor page with a soft glow falloff: bright centre, greyer edges and corners (reference)"""
    m = src.copy(); m.name = "M_SCU_Screen"
    nt = m.node_tree
    em = next(n for n in nt.nodes if n.type == "EMISSION")
    em.inputs["Strength"].default_value *= GLOW         # only ever seen in the close-ups
    link = next(l for l in nt.links if l.to_socket == em.inputs["Color"])
    col = link.from_socket; nt.links.remove(link)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sub = nt.nodes.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    mul = nt.nodes.new("ShaderNodeVectorMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = (1.0, 0.0, 0.62)
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.18; mr.inputs["From Max"].default_value = 0.62
    mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = VIGNETTE
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
    nt.links.new(tc.outputs["Generated"], sub.inputs[0]); nt.links.new(sub.outputs[0], mul.inputs[0])
    nt.links.new(mul.outputs[0], ln.inputs[0]); nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
    nt.links.new(col, mx.inputs[6]); nt.links.new(mr.outputs[0], mx.inputs[7])
    nt.links.new(mx.outputs[2], em.inputs["Color"])
    return m


VIGNETTE = 0.86


def build(bpy):
    sc = bpy.context.scene
    obs = []
    # ---- room: warm desk, near-black wall, faint purple window edge at the far right (reference)
    bm = bmesh.new()
    _box(bm, -1.4, 1.4, -1.2, 0.45, -0.04, 0.0, 0)
    _box(bm, -1.6, 1.6, 0.45, 0.47, -0.04, 2.0, 1)
    _box(bm, 0.43, 0.52, 0.44, 0.45, 0.62, 2.0, 2)
    _box(bm, -0.035, 0.035, 0.44, 0.45, 0.80, 0.89, 3, bevel=0.012)
    obs.append(_obj(bpy, "SCU_Room", bm, [_mat(bpy, "M_SCU_Desk", (0.15, 0.058, 0.028), 0.7),
                                          _mat(bpy, "M_SCU_Wall", (0.016, 0.012, 0.012), 0.95),
                                          _mat(bpy, "M_SCU_Window", (0.10, 0.06, 0.22), 0.9, emit=0.25),
                                          _mat(bpy, "M_SCU_WallThing", (0.030, 0.028, 0.034), 0.8)]))
    # ---- monitor: thin dark bezel (heavier on top), neck, flat base (reference)
    h = SCREEN_H / 2; w = SCREEN_W / 2
    z0, z1 = SCREEN_Z - h, SCREEN_Z + h
    bm = bmesh.new()
    _box(bm, -w - 0.006, w + 0.006, 0.0, 0.028, z0 - 0.012, z1 + 0.020, 0)
    _box(bm, -0.022, 0.022, 0.030, 0.060, 0.018, z0, 0)
    _box(bm, -0.115, 0.115, -0.050, 0.085, 0.0, 0.020, 1, bevel=0.004)
    obs.append(_obj(bpy, "SCU_Monitor", bm, [_mat(bpy, "M_SCU_Bezel", (0.012, 0.012, 0.016), 0.45),
                                             _mat(bpy, "M_SCU_Base", (0.035, 0.032, 0.040), 0.5)]))
    # screen: the live monitor pages (same material as the room's monitor, so pages change on the same frames)
    me = bpy.data.meshes.new("SCU_Screen")
    bm = bmesh.new()
    vs = [bm.verts.new(c) for c in ((-w, -0.001, z0), (w, -0.001, z0), (w, -0.001, z1), (-w, -0.001, z1))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new("UVMap")
    for l in f.loops:
        l[uv].uv = ((l.vert.co.x + w) / (2 * w), (l.vert.co.z - z0) / (2 * h))
    f.normal_update()
    if f.normal.y > 0:                       # face the camera (-y)
        bmesh.ops.reverse_faces(bm, faces=[f])
    bm.to_mesh(me); bm.free()
    me.materials.append(_vignette(bpy, bpy.data.materials["M_RetellMonitor"]))
    scr = bpy.data.objects.new("SCU_Screen", me); sc.collection.objects.link(scr); scr.location = ORIGIN
    obs.append(scr)
    # ---- keyboard: small, straight, low under the stand, left of centre; big dark keys (reference)
    bm = bmesh.new()
    kx0, kx1, ky0, ky1 = -0.128, -0.006, -0.42, -0.185
    _box(bm, kx0, kx1, ky0, ky1, 0.0, 0.014, 0, bevel=0.003)
    p = (kx1 - kx0 - 0.008) / 4
    r = 0
    y = ky1 - 0.006
    while y - p > ky0:
        for c in range(4):
            x = kx0 + 0.004 + c * p
            _box(bm, x + 0.003, x + p - 0.003, y - p + 0.003, y - 0.003, 0.014, 0.022, 1)
        y -= p; r += 1
    obs.append(_obj(bpy, "SCU_Keyboard", bm, [_mat(bpy, "M_SCU_KbBase", (0.014, 0.014, 0.018), 0.5),
                                              _mat(bpy, "M_SCU_Keys", (0.010, 0.012, 0.022), 0.45)]))
    # ---- 3 colourful books at the right edge: orange at the bottom, blue, yellow on top (user spec)
    bm = bmesh.new()
    _box(bm, 0.175, 0.420, -0.030, 0.120, 0.000, 0.026, 0)
    _box(bm, 0.168, 0.405, -0.040, 0.110, 0.026, 0.050, 1)
    _box(bm, 0.180, 0.415, -0.035, 0.105, 0.050, 0.070, 2)
    obs.append(_obj(bpy, "SCU_Books", bm, [_mat(bpy, "M_SCU_BookOrange", (0.85, 0.28, 0.04), 0.6),
                                           _mat(bpy, "M_SCU_BookBlue", (0.035, 0.11, 0.30), 0.6),
                                           _mat(bpy, "M_SCU_BookYellow", (0.85, 0.60, 0.04), 0.6)]))
    # ---- lamp: low-poly cone shade, opening toward the camera and down-right, bulb glowing; pole behind the monitor
    head = Vector((-0.345, 0.16, 0.680))   # further left: centred captions clear it (user: same caption alignment)
    aim = Vector((0.95, -0.60, -0.80)).normalized()
    bm = bmesh.new()
    o = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.038, radius2=0.098, depth=0.115)
    q = aim.to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(head) @ q, verts=o["verts"])
    o2 = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.028)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(head + aim * 0.055), verts=o2["verts"])
    for f in {f for v in o2["verts"] for f in v.link_faces}:
        f.material_index = 1
    back = head - aim * 0.062
    o3 = bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.010, radius2=0.010, depth=back.z)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector((back.x, back.y + 0.01, back.z / 2))), verts=o3["verts"])
    for f in {f for v in o3["verts"] for f in v.link_faces}:
        f.material_index = 2
    obs.append(_obj(bpy, "SCU_Lamp", bm, [_mat(bpy, "M_SCU_Shade", (0.22, 0.075, 0.03), 0.8, emit=0.03),
                                          _emit(bpy, "M_SCU_Bulb", (1.0, 0.90, 0.72), 12.0),
                                          _mat(bpy, "M_SCU_Pole", (0.30, 0.10, 0.04), 0.7)]))
    # ---- lights
    obs.append(_light(bpy, "SCU_Bulb", "POINT", 5.0, (1.0, 0.62, 0.32), tuple(head + aim * 0.06), size=0.03))
    obs.append(_light(bpy, "SCU_ShadeFill", "AREA", 2.5, (1.0, 0.55, 0.30), (-0.55, -0.25, 0.85), aim=tuple(head), size=0.3))
    obs.append(_light(bpy, "SCU_DeskPool", "AREA", 7.0, (1.0, 0.42, 0.16), (0.0, -0.12, 0.60), aim=(0.0, -0.08, 0.0), size=0.5))
    obs.append(_light(bpy, "SCU_FrontFill", "AREA", 4.0, (1.0, 0.55, 0.30), (-0.2, -0.9, 0.35), aim=(0.0, -0.2, 0.0), size=0.6))
    # ---- cameras: dead straight and level on the screen centre; push-in by lens over each cut
    marks = sorted((m.frame, m.camera.name if m.camera else "") for m in sc.timeline_markers)
    ends = {}
    for i, (fr, c) in enumerate(marks):
        ends.setdefault(c, []).append((fr, marks[i + 1][0] - 1 if i + 1 < len(marks) else sc.frame_end))
    D = (SCREEN_W / FILL) * LENS / 36.0
    for cn in CAMS:
        cam = bpy.data.objects.get(cn)
        if cam is None:
            continue
        cam.animation_data_clear(); cam.data.animation_data_clear()
        cam.location = ORIGIN + Vector((0.0, -D, SCREEN_Z))
        cam.rotation_euler = (math.radians(90), 0.0, 0.0)
        cd = cam.data
        cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36.0; cd.shift_x = cd.shift_y = 0.0
        cd.clip_start = 0.02; cd.clip_end = 20.0
        cd.dof.use_dof = True; cd.dof.focus_object = None; cd.dof.focus_distance = D; cd.dof.aperture_fstop = 4.0
        for f0, f1 in ends.get(cn, []):
            cd.lens = LENS; cd.keyframe_insert("lens", frame=f0)
            cd.lens = LENS * PUSH; cd.keyframe_insert("lens", frame=f1)
        cd.lens = LENS
    for ob in obs:
        for fr, c in marks:
            ob.hide_render = c not in CAMS
            ob.keyframe_insert("hide_render", frame=fr)
    # screen glows a touch brighter in its close-ups (CONSTANT per cut)
    mon = bpy.data.materials["M_RetellMonitor"]
    em = next((n for n in mon.node_tree.nodes if n.type == "EMISSION"), None)
    if em is not None:
        base = em.inputs["Strength"].default_value
        for fr, c in marks:
            em.inputs["Strength"].default_value = base * GLOW if c in CAMS else (base * WIDE_GLOW if c in WIDE_CAMS else base)
            em.inputs["Strength"].keyframe_insert("default_value", frame=fr)
        em.inputs["Strength"].default_value = base
        act = mon.node_tree.animation_data.action
        fcs = act.fcurves if hasattr(act, "fcurves") else [f for l in act.layers for st in l.strips for cb in st.channelbags for f in cb.fcurves]
        for fc in fcs:
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    return obs
