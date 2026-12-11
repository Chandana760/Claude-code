"""A modern smartphone modelled in Blender (bpy/bmesh), one mesh with material slots.

Local axes: width on X, thickness on Y, height on Z, origin at the centre.
The screen faces +Y (toward the person holding it); the back with the camera
module faces -Y (toward a camera in front of her).
"""
import math
import bmesh
import bpy
from mathutils import Matrix, Vector


def _mat(name, col, metal=0.0, rough=0.4, emit=None, es=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = es
    return m


def _slab(bm, w, t, h, r, center, mi, segs=8):
    """Box w×t×h with its four Y-parallel edges rounded to radius r (phone outline)."""
    before = set(bm.faces)
    res = bmesh.ops.create_cube(bm, size=1.0)
    vs = res["verts"]
    for v in vs:
        v.co = Vector((v.co.x * w, v.co.y * t, v.co.z * h))
    edges = {e for v in vs for e in v.link_edges
             if abs((e.verts[0].co - e.verts[1].co).normalized().y) > 0.99}
    bmesh.ops.bevel(bm, geom=list(edges), offset=r, segments=segs, affect="EDGES", profile=0.5)
    faces = [f for f in bm.faces if f not in before]
    for v in {v for f in faces for v in f.verts}:
        v.co += Vector(center)
    for f in faces:
        f.material_index = mi


def _disc(bm, r, depth, center, mi, segs=24):
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=depth,
                                matrix=Matrix.Translation(Vector(center)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    for f in {f for v in res["verts"] for f in v.link_faces}:
        f.material_index = mi


def build_phone(name="Phone", size=(0.074, 0.009, 0.152), color=(0.012, 0.012, 0.016), skin=None, camera=True):
    W, T, H = size
    me = bpy.data.meshes.new(name)
    mats = [
        _mat("M_PhoneFrame", (0.04, 0.04, 0.045), 0.9, 0.3),               # 0 metal frame
        _mat("M_PhoneBack", tuple(color), 0.0, 0.6),                        # 1 glass back
        _mat("M_PhoneScreen", (0.01, 0.012, 0.02), 0.0, 0.08, (0.25, 0.35, 0.6), 0.5),  # 2 screen
        _mat("M_PhoneLens", (0.004, 0.004, 0.007), 0.3, 0.05),             # 3 lens glass
        _mat("M_PhoneRing", (0.05, 0.05, 0.06), 1.0, 0.35),                # 4 lens rings
        _mat("M_PhoneFlash", (0.25, 0.23, 0.2), 0.0, 0.4),                 # 5 flash
    ]
    if skin is not None:
        mats.append(skin)
    for m in mats:
        me.materials.append(m)

    bm = bmesh.new()
    r = min(W, H) * 0.14
    _slab(bm, W, T * 0.80, H, r, (0, 0, 0), 0)                                         # frame
    _slab(bm, W - 0.0012, 0.0010, H - 0.0012, r - 0.0006, (0, -T * 0.40 - 0.0004, 0), 1)  # back glass
    _slab(bm, W - 0.0012, 0.0010, H - 0.0012, r - 0.0006, (0, T * 0.40 + 0.0004, 0), 2)   # screen
    # camera module: top corner of the back, on +X (reads top-left from in front of her); camera=False: clean flat back
    cs = W * 0.40
    cx, cz = W / 2 - cs / 2 - W * 0.07, H / 2 - cs / 2 - W * 0.07
    yb = -T * 0.40 - 0.0009
    if camera:
        _slab(bm, cs, 0.0016, cs, cs * 0.24, (cx, yb - 0.0008, cz), 1)
        lr = cs * 0.17
        for dx, dz in ((-cs * 0.22, cs * 0.22), (-cs * 0.22, -cs * 0.22), (cs * 0.22, 0.0)):
            _disc(bm, lr * 1.28, 0.0014, (cx + dx, yb - 0.0022, cz + dz), 4)
            _disc(bm, lr, 0.0010, (cx + dx, yb - 0.0030, cz + dz), 3)
        _disc(bm, lr * 0.45, 0.0008, (cx + cs * 0.22, yb - 0.0020, cz + cs * 0.30), 5, 12)
    # side buttons
    for x, z, h in ((W / 2, H * 0.20, H * 0.08), (W / 2, H * 0.09, H * 0.08), (-W / 2, H * 0.14, H * 0.12)):
        res = bmesh.ops.create_cube(bm, size=1.0)
        for v in res["verts"]:
            v.co = Vector((v.co.x * 0.0018 + x, v.co.y * T * 0.35, v.co.z * h + z))
        for f in {f for v in res["verts"] for f in v.link_faces}:
            f.material_index = 0
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


import os as _os
_MS = float(_os.environ.get("MITTEN_SCALE", 1.0))           # episode can shrink both hands together (SET_ENV)
MITTEN_RADII = tuple(r * _MS for r in (0.0275, 0.0225, 0.0325))   # 0.055 x 0.045 x 0.065 at scale 1 (both hands identical)
MITTEN_TUCK = _os.environ.get("MITTEN_TUCK", "0") == "1"      # phone hand hides behind the phone, a sliver shows at the edge


def mitten_mesh(name, color):
    """The one shared hand shape: subdivided icosphere scaled to MITTEN_RADII, flat-shaded, skin #F2B89B."""
    m = bpy.data.materials.get("M_PhoneHand")
    if m is None:
        m = bpy.data.materials.new("M_PhoneHand"); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = 0.6
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    out = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in out["verts"]:
        v.co = Vector((v.co.x * MITTEN_RADII[0], v.co.y * MITTEN_RADII[1], v.co.z * MITTEN_RADII[2]))
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = False
    me.materials.append(m)
    return me


def build_phone_slate(name="Phone", size=(0.075, 0.012, 0.145), color=(0.0129, 0.0144, 0.0176),
                      hand_color=(0.888, 0.479, 0.330), metal=0.4, rough=0.35):
    """Low-poly phone: a box with a Bevel modifier (0.004, 2 segments), charcoal-slate back
    (roughness 0.35, metallic 0.4) so its bevelled edges catch a rim highlight, a dark screen on +Y
    (toward her), plus a small flat-shaded hand holding its lower-left edge: a rounded palm behind
    the corner and two fingertips on the camera side. Returns (phone, wrist point in phone space)."""
    W, T, H = size
    back = bpy.data.materials.new("M_PhoneSlate"); back.use_nodes = True
    bs = back.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*color, 1); bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    scr = _mat("M_PhoneSlateScreen", (0.01, 0.012, 0.02), 0.0, 0.08, (0.25, 0.35, 0.6), 0.5)
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    res = bmesh.ops.create_cube(bm, size=1.0)
    for v in res["verts"]:
        v.co = Vector((v.co.x * W, v.co.y * T, v.co.z * H))
    for f in bm.faces:
        f.material_index = 1 if f.normal.y > 0.9 else 0
    bm.to_mesh(me); bm.free()
    me.materials.append(back); me.materials.append(scr)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    bv = ob.modifiers.new("Bevel", "BEVEL"); bv.width = 0.004; bv.segments = 2; bv.limit_method = "NONE"

    skin = bpy.data.materials.new("M_PhoneHand"); skin.use_nodes = True
    sk = skin.node_tree.nodes["Principled BSDF"]
    sk.inputs["Base Color"].default_value = (*hand_color, 1); sk.inputs["Roughness"].default_value = 0.6
    hm = bpy.data.meshes.new("PhoneHand"); hb = bmesh.new()

    def blob(r, sc, c):
        out = bmesh.ops.create_icosphere(hb, subdivisions=2, radius=r)   # rounded mitten, still faceted
        for v in out["verts"]:
            v.co = Vector((v.co.x * sc[0] + c[0], v.co.y * sc[1] + c[1], v.co.z * sc[2] + c[2]))
    x0, zb = -W / 2, -H / 2
    def block(size, c, bev):                                                    # bevelled low-poly box
        out = bmesh.ops.create_cube(hb, size=1.0)
        vs = out["verts"]
        for v in vs:
            v.co = Vector((v.co.x * size[0] + c[0], v.co.y * size[1] + c[1], v.co.z * size[2] + c[2]))
        es = list({e for v in vs for e in v.link_edges})
        bmesh.ops.bevel(hb, geom=es, offset=bev, segments=1, affect="EDGES", profile=0.5)
    # smooth plump mitten (0.055 x 0.045 x 0.065) wrapped round the lower-left edge, no flat faces
    pc = (x0 + 0.004, 0.0, zb + 0.040)
    if MITTEN_TUCK:                     # behind the phone (her side, +Y); only its left edge peeks past the phone's edge
        pc = (x0 + MITTEN_RADII[0] * 0.05, T / 2 + MITTEN_RADII[1] * 0.45, zb + 0.035)
    blob(1.0, MITTEN_RADII, pc)
    hb.to_mesh(hm); hb.free()
    for p in hm.polygons:
        p.use_smooth = False                                                    # flat-shaded low poly
    hm.materials.append(skin)
    hand = bpy.data.objects.new("PhoneHand", hm); bpy.context.scene.collection.objects.link(hand)
    hand.parent = ob
    wrist = (pc[0] - 0.014, 0.0, pc[2] - 0.016) if not MITTEN_TUCK else (pc[0] - 0.030, pc[1], pc[2] - 0.020)                             # sleeve cuff meets the palm from the bottom-left
    return ob, wrist
