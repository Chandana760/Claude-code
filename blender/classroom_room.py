"""
Alternate set: night "classroom" lesson.

Run AFTER cozy_desk_studio.py + desk_characters.py (animate.py does this with
`--set classroom`). Keeps the window, city and sky of the standard room and turns
the desk corner into a little lesson:
  * whiteboard on an easel behind the desk (text from the episode's BOARD_IMAGE,
    or a blank title line for a test)
  * Claude standing on a stack of coloured books on the desk, holding a pointer
  * Maya in her chair on the right, turned toward the board, arms crossed
  * bookshelf, hanging ivy and pink neon strips; mug, pencil cup, notebook
Maya and Claude themselves are unchanged (character lock). Cameras:
  Cam_Wide   - the whole lesson: board, Claude on the books, Maya at the right
  Cam_Mascot - Claude close with his pointer, room lights soft behind
  Cam_Human  - Maya three-quarter, looking at the board / Claude
"""
import math
import os

import bmesh
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

R = math.radians


def hx(h):
    def c(v):
        v /= 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return tuple(c(int(h[i:i + 2], 16)) for i in (1, 3, 5))


def _mat(name, color, rough=0.8, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        for n in ("Emission Color", "Emission"):
            if n in b.inputs:
                b.inputs[n].default_value = (*color, 1)
                break
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*color, 1)
    return m


def _mesh(name, builders, material, coll, parent=None):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for b in builders:
        b(bm)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def _box(loc, size, bevel=0.0, rot=(0, 0, 0)):
    mtx = Matrix.LocRotScale(Vector(loc), Euler(tuple(R(a) for a in rot)), Vector(size))

    def b(bm):
        vs = bmesh.ops.create_cube(bm, size=1.0, matrix=mtx)["verts"]
        if bevel:
            es = list({e for v in vs for e in v.link_edges})
            bmesh.ops.bevel(bm, geom=vs + es, offset=bevel, segments=2, affect="EDGES", profile=0.5)
    return b


def _cyl(p1, p2, r, seg=8):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    mtx = Matrix.Translation((p1 + p2) / 2) @ q.to_matrix().to_4x4()
    return lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg,
                                            radius1=r, radius2=r, depth=d.length, matrix=mtx)


def _leaf(loc, size, rot):
    mtx = Matrix.LocRotScale(Vector(loc), Euler(tuple(R(a) for a in rot)), Vector((size, size * 0.12, size * 0.75)))
    return lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=mtx)


def _area(name, coll, loc, target, color, energy, size):
    ld = bpy.data.lights.get(name) or bpy.data.lights.new(name, "AREA")
    ld.color, ld.energy, ld.size = color, energy, size
    ob = bpy.data.objects.new(name, ld)
    coll.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if hasattr(ob, "visible_camera"):
        ob.visible_camera = False
    return ob


def _aim_cam(name, loc, target, lens, fstop, focus=None):
    cam = bpy.data.objects[name]
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = fstop
    if focus is not None:
        cam.data.dof.focus_object = focus
    if "base_lens" in cam:
        del cam["base_lens"]


def board_texture(path, title="", lines=()):
    """Whiteboard face: marker title + rule (and optional lines) as an image."""
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1400, 980
    img = Image.new("RGB", (W, H), (246, 246, 242))
    d = ImageDraw.Draw(img)
    font_t = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 78)
    font_l = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 58)
    if title:
        d.text((W / 2, 120), title, font=font_t, fill=(30, 32, 40), anchor="mm")
    d.line((140, 200, W - 140, 200), fill=(30, 32, 40), width=8)
    for k, (txt, col) in enumerate(lines):
        d.text((180, 300 + k * 110), txt, font=font_l, fill=col, anchor="lm")
    img.save(path)
    return path


# Layout (metres)
DESK_X = -0.48                                  # desk slides left; Maya's chair sits at the right
PODIUM = Vector((-0.62, -0.04, 0.77))           # Claude's step podium, nearer Maya so the wide holds board + both (reference)
BOARD = Vector((-0.20, 0.55, 1.98))             # whiteboard centre (on its easel): big, high, straight-on (reference)
BOARD_W, BOARD_H = 1.62, 1.05                   # standard board for every classroom reel; only the writing changes
if os.environ.get("CLASS_BOARD"):                # episode override "w,h,cx,cz" (bigger board for some reels)
    _bw, _bh, _bx, _bz = (float(v) for v in os.environ["CLASS_BOARD"].split(","))
    BOARD_W, BOARD_H, BOARD = _bw, _bh, Vector((_bx, 0.55, _bz))
if os.environ.get("CLASS_PODIUM"):               # episode override "x,y": Claude's spot on the desk
    _px, _py = (float(v) for v in os.environ["CLASS_PODIUM"].split(","))
    PODIUM = Vector((_px, _py, PODIUM.z))
MAYA = Vector((0.54, -0.02, -0.075))                # her chair
MAYA_YAW = -62                                  # turned toward the board / Claude
FONT_HAND = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "PatrickHand-Regular.ttf")
FONT_BOARD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "ComicNeue-Bold.otf")   # bold rounded board writing (standard)


def _tube(points, r0, r1, seg=10):
    """Swept tube through points (simple frames), capped - for legs."""
    def b(bm):
        P = [Vector(p) for p in points]
        rings, ref = [], Vector((1, 0, 0))
        for k, p in enumerate(P):
            tan = (P[min(len(P) - 1, k + 1)] - P[max(0, k - 1)]).normalized()
            side = tan.cross(ref)
            if side.length < 1e-3:
                side = tan.cross(Vector((0, 1, 0)))
            side.normalize()
            up = side.cross(tan).normalized()
            r = r0 + (r1 - r0) * k / (len(P) - 1)
            rings.append([bm.verts.new(p + (side * math.cos(2 * math.pi * a / seg) + up * math.sin(2 * math.pi * a / seg)) * r)
                          for a in range(seg)])
        for k in range(len(rings) - 1):
            for a in range(seg):
                bm.faces.new((rings[k][a], rings[k][(a + 1) % seg], rings[k + 1][(a + 1) % seg], rings[k + 1][a]))
        for ring in (rings[0], rings[-1]):
            bm.faces.new(ring)
    return b


def _ico(loc, r, scale=(1, 1, 1), sub=2):
    mtx = Matrix.LocRotScale(Vector(loc), None, Vector(scale))
    return lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r, matrix=mtx)


def smooth_by_angle(me, deg=40.0, verts=None):
    """Soft low-poly shading: faces shade smooth except across edges sharper than `deg`.
    If `verts` is given, only faces whose vertices are all in that set are softened."""
    bm = bmesh.new(); bm.from_mesh(me)
    lim = math.radians(deg)
    for f in bm.faces:
        f.smooth = verts is None or all(v.index in verts for v in f.verts)
    sharp = {e.index for e in bm.edges if not e.is_manifold or (len(e.link_faces) == 2 and e.calc_face_angle(0) > lim)}
    bm.to_mesh(me); bm.free()
    attr = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
    for i, d in enumerate(attr.data):
        d.value = i in sharp


def build_seated_body(root, coll):
    """Her lower body for sitting (hips, legs, sneakers) - the bust above is untouched."""
    pants = _mat("M_Char_Pants", hx("#3B4A6B"), rough=0.85)            # mid denim
    shoe = _mat("M_Maya_Shoes", (0.80, 0.80, 0.78), rough=0.6)             # her shoes from the desk set (desk_extras.legs)
    sole = _mat("M_Maya_Soles", (0.25, 0.25, 0.27), rough=0.8)
    legs = []
    legs.append(_box((0, 0.02, 0.63), (0.34, 0.30, 0.14), bevel=0.05))       # hips (inside the jacket)
    for sx in (1, -1):
        x = sx * 0.105
        legs.append(_tube([(x, 0.02, 0.62), (x, -0.18, 0.615), (x * 1.03, -0.34, 0.60), (x * 1.04, -0.41, 0.55),
                           (x * 1.05, -0.43, 0.42), (x * 1.06, -0.44, 0.26), (x * 1.06, -0.46, 0.13)], 0.092, 0.058, seg=16))   # ankle tapers into the shoe (no cut edge)
    ob = _mesh("Human_Legs", legs, pants, coll, parent=root)
    for p in ob.data.polygons:                                           # clean trouser legs (no chipped facets)
        p.use_smooth = True
    # same shoes as the desk set (white with a dark sole), resting ON the floor: the root sits 7.5 cm below it
    zf = 0.075
    _mesh("Human_Shoes", [_box((sx * 0.11, -0.50, 0.045 + zf), (0.15, 0.25, 0.08), bevel=0.02) for sx in (1, -1)],
          shoe, coll, parent=root)
    _mesh("Human_ShoeSoles", [_box((sx * 0.11, -0.50, 0.008 + zf), (0.155, 0.255, 0.016), bevel=0.005) for sx in (1, -1)],
          sole, coll, parent=root)
    return ob


def build_chair(root, coll):
    """Ergonomic office chair: padded waterfall seat, lumbar-curved back, armrests,
    gas lift and a five-star base on caster wheels (mustard upholstery, graphite frame)."""
    up = _mat("M_Chair_Teal", hx("#2E5E66"), rough=0.8)
    frame = _mat("M_Chair_Frame", hx("#2B2B31"), rough=0.4)
    wheel = _mat("M_Chair_Wheel", hx("#151518"), rough=0.5)
    seat = [_box((0, 0.06, 0.505), (0.50, 0.46, 0.08), bevel=0.035),               # padded seat
            _box((0, -0.16, 0.49), (0.48, 0.06, 0.06), bevel=0.025, rot=(-25, 0, 0))]  # waterfall front edge
    back = []
    for k, (y, z, h, tilt) in enumerate(((0.23, 0.66, 0.17, -2), (0.25, 0.82, 0.17, -6), (0.27, 0.98, 0.18, -10), (0.29, 1.12, 0.12, -12))):
        back.append(_box((0, y, z), (0.52 - 0.02 * k, 0.08, h), bevel=0.03, rot=(tilt, 0, 0)))   # lumbar -> upper back curve
    _mesh("Maya_Chair_Cushions", seat + back, up, coll, parent=root)
    parts = [_cyl((0, 0.06, 0.46), (0, 0.06, 0.16), 0.03),                          # gas lift
             _cyl((0, 0.06, 0.16), (0, 0.06, 0.10), 0.045),
             _box((0, 0.06, 0.455), (0.26, 0.24, 0.03)),                           # seat mechanism
             _box((0, 0.19, 0.55), (0.06, 0.05, 0.14), rot=(-10, 0, 0))]            # back bracket
    for sx in (1, -1):                                                              # armrests
        parts += [_box((sx * 0.27, 0.12, 0.56), (0.035, 0.05, 0.16)),
                  _box((sx * 0.27, 0.06, 0.645), (0.07, 0.28, 0.035), bevel=0.014)]
    wheels = []
    for k in range(5):                                                              # star base + casters
        a = math.radians(90 + k * 72)
        end = (0.31 * math.cos(a), 0.06 + 0.31 * math.sin(a))
        parts.append(_cyl((0, 0.06, 0.11), (end[0], end[1], 0.075), 0.022))
        parts.append(_cyl((end[0], end[1], 0.075), (end[0], end[1], 0.055), 0.012))
        wheels.append(_cyl((end[0] - 0.025, end[1], 0.03), (end[0] + 0.025, end[1], 0.03), 0.03, seg=10))
    _mesh("Maya_Chair_Frame", parts, frame, coll, parent=root)
    _mesh("Maya_Chair_Wheels", wheels, wheel, coll, parent=root)


def apply_classroom_set():
    sc = bpy.context.scene
    sc["set"] = "classroom"
    room = bpy.data.collections.get("Background")
    lights = bpy.data.collections.get("Lighting")
    chars = bpy.data.collections.get("Characters") or room

    # 1. Clean lesson desk: mug at one end, pen holder + notebook at the other
    for name in ("Monitor", "Keyboard", "DeskLamp", "Plant", "StickyNotes"):
        root = bpy.data.objects.get(name)
        if root:
            for o in [root] + list(root.children_recursive):
                bpy.data.objects.remove(o, do_unlink=True)
    desk = bpy.data.objects["Desk"]
    desk.location.x = DESK_X
    desk.location.z = 0.02                                   # a touch higher: her crossed arms rest on it
    top_ob = bpy.data.objects.get("Desk_Top")
    if top_ob:
        top_ob.scale.x = 0.88                                  # desk end reaches her: crossed arms rest on it (reference)
        top_ob.location.x += 0.055
        top_ob.scale.y = 1.60                                  # deeper toward camera: desk top fills the bottom of the wide (reference)
        top_ob.location.y -= 0.21
    apron = bpy.data.objects.get("Desk_Apron")
    if apron:                                                  # under-panel matches the shortened top (no brown slab on her leg)
        apron.scale.x *= 0.74
        apron.location.x -= 0.02
    old_legs = bpy.data.objects.get("Desk_Legs")
    if old_legs:
        legs_mat = old_legs.data.materials[0]
        bpy.data.objects.remove(old_legs, do_unlink=True)
        _mesh("Desk_Legs", [_box((DESK_X + (0.34 if sx > 0 else -0.56), (0.27 if sy > 0 else -0.70), 0.375), (0.05, 0.05, 0.75)) for sx in (1, -1) for sy in (1, -1)],
              legs_mat, room)
    mug = bpy.data.objects.get("Mug")
    if mug:
        mug.location.x, mug.location.y, mug.location.z = -1.06, -0.14, 0.77
    PX, PY, PZ = -0.10, 0.12, 0.77
    _mesh("Pencil_Cup", [lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=0.042,
                                                          radius2=0.046, depth=0.11, matrix=Matrix.Translation((PX, PY, PZ + 0.055)))],
          _mat("M_PencilCup", hx("#3E5C76"), rough=0.6), room)
    pens = [(_cyl((PX + dx, PY + dy, PZ + 0.03), (PX + dx * 2.4, PY + dy * 2.4, PZ + 0.20), 0.0065, seg=6), c)
            for (dx, dy), c in (((0.012, 0.0), "#F2C14E"), ((-0.011, 0.01), "#E24B5B"), ((0.0, -0.013), "#3D7DD8"))]
    for k, (b, c) in enumerate(pens):
        _mesh(f"Pen_{k}", [b], _mat(f"M_Pen_{k}", hx(c), rough=0.5), room)
    _mesh("Notebook", [_box((-0.22, -0.18, 0.785), (0.22, 0.16, 0.03), bevel=0.004, rot=(0, 0, 6)),
                       _box((-0.215, -0.18, 0.81), (0.20, 0.15, 0.02), bevel=0.004, rot=(0, 0, -4))],
          _mat("M_Notebook", hx("#7FB7A4"), rough=0.7), room)

    # 2. Claude on a stack of books, with his teaching pointer
    top_m = _mat("M_Podium_Top", hx("#F1E6D2"), rough=0.7)
    # Claude's own stand (not the reference's plain blocks): real hardcovers - boards, spine and cream
    # page block - stacked a little askew, with a closed laptop on top for him to stand on
    pages_m = _mat("M_Book_Pages", hx("#F3E9D2"), rough=0.85)
    books = (("#7A4E33", 0.25, 0.20, 0.068, 3), ("#E3B93A", 0.24, 0.19, 0.072, -4),     # bottom -> top: brown, yellow,
             ("#6C3EA0", 0.25, 0.19, 0.066, 5), ("#3E9A5C", 0.24, 0.19, 0.074, -2))       # purple, green (reference stack)
    z = PODIUM.z
    for k, (col, bx, by, bz, rz) in enumerate(books):
        _mesh(f"Claude_Book_{k}", [_box((PODIUM.x + 0.008 * ((-1) ** k), PODIUM.y, z + bz / 2), (bx, by, bz), bevel=0.012, rot=(0, 0, rz))],
              _mat(f"M_Book_{k}", hx(col), rough=0.75), room)
        z += bz
    PH = z - PODIUM.z
    top = PODIUM.z + PH
    mroot = bpy.data.objects["Mascot_Root"]
    mroot.location = (PODIUM.x, PODIUM.y, top)
    mroot.rotation_euler = (0, 0, R(float(os.environ.get("CLASS_CLAUDE_YAW", "28"))))   # episode can set how he faces (reference: camera, a touch toward Maya)
    bounce = bpy.data.objects.get("Mascot_Bounce") or mroot
    bpy.context.view_layer.update()
    # pointer pivots at his right side; animate.py swings it to whatever is being written
    ptr_m = _mat("M_Pointer", hx("#FFF4DE"), rough=0.4, emit=0.6)     # bright stick that reads in the wide (reference)
    ptr = _mesh("Claude_Pointer", [_cyl((0, 0, 0), (0, 0, 0.84), 0.011, seg=8),
                                   _cyl((0, 0, 0.84), (0, 0, 0.86), 0.014, seg=8)], ptr_m, room)
    pivot_world = mroot.matrix_world @ Vector((0.075, -0.12, 0.07))   # held at his right side, in front of his body at eye height (reference)
    ptr.parent = bounce
    ptr.matrix_parent_inverse = bounce.matrix_world.inverted()
    ptr.location = pivot_world
    ptr.rotation_mode = "QUATERNION"
    rest_dir = (Vector((BOARD.x - 0.30, BOARD.y, BOARD.z - 0.20)) - pivot_world).normalized()
    ptr.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(rest_dir)
    sc["pointer_pivot"] = tuple(pivot_world)

    # 3. Whiteboard on an easel, marker tray with markers; animate.py writes on it line by line
    frame_m = _mat("M_Board_Frame", hx("#A7B1C2"), rough=0.3, emit=0.15)   # thick grey metal frame (reference)
    bw, bh = BOARD_W, BOARD_H
    F = 0.032                                                            # frame bar width, standing proud of the board face
    _mesh("Board_Frame", [_box((BOARD.x, BOARD.y + 0.012, BOARD.z), (bw + 2 * F, 0.03, bh + 2 * F), bevel=0.006),
                          _box((BOARD.x, BOARD.y - 0.012, BOARD.z + bh / 2 + F / 2 - 0.004), (bw + 2 * F, 0.03, F), bevel=0.006),
                          _box((BOARD.x, BOARD.y - 0.012, BOARD.z - bh / 2 - F / 2 + 0.004), (bw + 2 * F, 0.03, F), bevel=0.006),
                          _box((BOARD.x - bw / 2 - F / 2 + 0.004, BOARD.y - 0.012, BOARD.z), (F, 0.03, bh + 2 * F), bevel=0.006),
                          _box((BOARD.x + bw / 2 + F / 2 - 0.004, BOARD.y - 0.012, BOARD.z), (F, 0.03, bh + 2 * F), bevel=0.006),
                          _box((BOARD.x, BOARD.y - 0.045, BOARD.z - bh / 2 - F - 0.008), (bw * 0.75, 0.08, 0.016))],   # marker tray
          frame_m, room)
    for k, c in enumerate(("#2F5FD0", "#D83A3A", "#2E9E5B", "#222222")):
        _mesh(f"Board_Marker_{k}", [_cyl((BOARD.x - 0.30 + k * 0.09, BOARD.y - 0.055, BOARD.z - bh / 2 - 0.020),
                                         (BOARD.x - 0.23 + k * 0.09, BOARD.y - 0.035, BOARD.z - bh / 2 - 0.020), 0.009, seg=6)],
              _mat(f"M_Marker_{k}", hx(c), rough=0.4), room)
    legs_m = _mat("M_Easel", (0.10, 0.10, 0.12), rough=0.5)
    stand_m = _mat("M_Board_Stand", hx("#A7B1C2"), rough=0.3, emit=0.15)         # light metal stand: two upright legs (reference)
    bot = BOARD.z - BOARD_H / 2
    LX = BOARD_W / 2 + 0.0                                                 # legs drop straight from the frame's bottom corners
    _mesh("Board_Easel", [_box((BOARD.x + sx * LX, BOARD.y + 0.0, bot / 2), (0.04, 0.04, bot), bevel=0.005) for sx in (-1, 1)] +
                         [_box((BOARD.x + sx * LX, BOARD.y + 0.0, 0.015), (0.07, 0.40, 0.03), bevel=0.006) for sx in (-1, 1)],
          stand_m, room)
    test_png = os.path.join(os.environ.get("BOARD_DIR") or os.path.dirname(bpy.data.filepath) or ".", "board_blank.png")
    img_path = board_texture(test_png, title="")
    bm_mat = bpy.data.materials.new("M_Board_Face")
    bm_mat.use_nodes = True
    nt = bm_mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.5                 # soft sheen; low specular keeps the marker black
    bsdf.inputs["Specular IOR Level" if "Specular IOR Level" in bsdf.inputs else "Specular"].default_value = 0.15
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.name = "BoardImage"
    tex.image = bpy.data.images.load(img_path, check_existing=False)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    for n in ("Emission Color", "Emission"):
        if n in bsdf.inputs:
            nt.links.new(tex.outputs["Color"], bsdf.inputs[n])
            break
    bsdf.inputs["Emission Strength"].default_value = 0.5          # a little self-light; the spotlight gives the glow
    me = bpy.data.meshes.new("Board_Face")
    bmx = bmesh.new()
    uv = bmx.loops.layers.uv.new()
    vs = [bmx.verts.new((BOARD.x + sx * bw / 2, BOARD.y - 0.004, BOARD.z + sz * bh / 2)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = bmx.faces.new(vs)
    for loop, (u, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = (u, v)
    bmx.to_mesh(me)
    bmx.free()
    me.materials.append(bm_mat)
    room.objects.link(bpy.data.objects.new("Board_Face", me))
    sc["board_geom"] = (BOARD.x, BOARD.y - 0.004, BOARD.z, bw, bh)
    sc["board_font"] = os.environ.get("CLASS_BOARD_FONT") or FONT_BOARD
    sc["board_title_font"] = os.environ.get("CLASS_BOARD_TITLE_FONT") or FONT_BOARD
    sc["board_title_size"] = int(os.environ.get("CLASS_BOARD_TITLE_SIZE", "92"))

    # 4. Maya: seated properly in her chair at the right, turned to the board
    root = bpy.data.objects["Human_Root"]
    old_chair = bpy.data.objects.get("Human_Chair")
    if old_chair:
        bpy.data.objects.remove(old_chair, do_unlink=True)
    root.location = MAYA
    root.rotation_euler = (0, 0, R(MAYA_YAW))
    build_seated_body(root, chars)
    # seen from the side/back in this set: one continuous, smooth jacket body from the seat to
    # the shoulders (open at the front over her tee) so no seams or trouser block show.
    # Her own crossed arms stay exactly as they are and rest on the end of the desk.
    cloth = bpy.data.materials.get("M_Char_Outfit")
    if cloth:
        def jacket_body(bm):
            """Tailored jacket body: elliptical rings lofted waist -> chest -> shoulders,
            open over the tee at the front, flat facets like the rest of her jacket."""
            rings_def = ((0.60, 0.185, 0.150, 0.030), (0.70, 0.215, 0.165, 0.020), (0.84, 0.250, 0.185, 0.010),
                         (0.97, 0.275, 0.185, 0.000), (1.05, 0.292, 0.168, 0.000), (1.11, 0.240, 0.135, 0.000),
                         (1.15, 0.120, 0.090, 0.000))   # low-poly shoulders are part of the jacket
            seg = 14
            rings = []
            for z, rx, ry, yc in rings_def:
                rings.append([bm.verts.new((rx * math.sin(2 * math.pi * k / seg), yc + ry * math.cos(2 * math.pi * k / seg), z))
                              for k in range(seg)])
            front = {k for k in range(seg) if abs(((k * 360 / seg) % 360) - 180) < 30}    # open front (angle 180 = -y)
            for r in range(len(rings) - 1):
                for k in range(seg):
                    k2 = (k + 1) % seg
                    if r >= 1 and (k in front and k2 in front):
                        continue
                    bm.faces.new((rings[r][k], rings[r][k2], rings[r + 1][k2], rings[r + 1][k]))
            bm.faces.new(list(reversed(rings[0])))
        # her front jacket panels + shoulder pieces keep only their front halves (front look unchanged);
        # the tailored body below forms the back and sides as one clean surface
        body = bpy.data.objects["Human_Body"]
        bmb = bmesh.new(); bmb.from_mesh(body.data); bmb.verts.ensure_lookup_table()
        seen, drop, soft_ids = set(), [], set()
        for v in bmb.verts:
            if v.index in seen:
                continue
            comp, stack = [], [v]; seen.add(v.index)
            while stack:
                x = stack.pop(); comp.append(x)
                for e in x.link_edges:
                    o = e.other_vert(x)
                    if o.index not in seen:
                        seen.add(o.index); stack.append(o)
            c = sum((p.co for p in comp), Vector()) / len(comp)
            if abs(c.y) < 0.03 and c.z > 0.85 and abs(c.x) < 0.17:   # the two jacket front panels only (shoulders stay whole)
                drop += [p for p in comp if p.co.y > 0.01]
            elif abs(c.y) < 0.03 and c.z > 0.95 and abs(c.x) >= 0.17:   # old round shoulder pieces: the jacket has shoulders now
                drop += comp
            elif (c - Vector((-0.07, -0.28, 0.885))).length < 0.07 and max(p.co.x for p in comp) - min(p.co.x for p in comp) > 0.30:
                for p in comp:                                  # top forearm lies ON the lower one (no cut-through seam)
                    p.co += Vector((0.0, -0.022, 0.03))
        bmesh.ops.delete(bmb, geom=drop, context="VERTS")
        bmb.to_mesh(body.data); bmb.free()
        hands = bpy.data.objects["Human_Hands"]
        for v in hands.data.vertices:                    # the top forearm's hand moves with it
            if (v.co - Vector((0.175, -0.345, 0.905))).length < 0.07:
                v.co += Vector((0.0, -0.022, 0.03))
        _mesh("Human_JacketBody", [jacket_body], cloth, chars, parent=root)   # faceted low-poly, like the rest of her
    build_chair(root, chars)
    sc["head_pose_offset"] = (R(-6), 0.0, R(10))        # chin up a touch, eyes on the board (cancels the desk-set turn)

    # 5. Room dressing: bookshelf, ivy, pink neon strips
    shelf_m = _mat("M_Shelf_Wood", (0.16, 0.08, 0.04), rough=0.7)
    SX, SY = 1.62, 1.00                     # well right of the board: only behind Maya, never peeking past the board
    parts = [_box((SX, SY, z), (0.70, 0.30, 0.03)) for z in (0.85, 1.25, 1.65, 2.05)]
    parts += [_box((SX - 0.36, SY, 1.10), (0.03, 0.30, 2.20)), _box((SX + 0.36, SY, 1.10), (0.03, 0.30, 2.20)),
              _box((SX, SY + 0.14, 1.10), (0.70, 0.02, 2.20))]
    _mesh("Bookshelf", parts, shelf_m, room)
    cols = ("#E24B5B", "#3D7DD8", "#F2C14E", "#4E8B5A", "#8E5BD0", "#F08A3C", "#2FA7A0", "#EDE4D3")
    k = 0
    for shelf_z in (0.865, 1.265, 1.665):
        x = SX - 0.32
        while x < SX + 0.30:
            w = 0.035 + 0.02 * ((k * 7) % 3) / 2
            h = 0.22 + 0.06 * ((k * 5) % 4) / 3
            tilt = 8 if k % 9 == 4 else 0
            _mesh(f"Shelf_Book_{k}", [_box((x + w / 2, SY - 0.02, shelf_z + h / 2), (w, 0.20, h), rot=(0, tilt, 0))],
                  _mat(f"M_ShelfBook_{k % len(cols)}", hx(cols[k % len(cols)]), rough=0.7), room)
            x += w + 0.006
            k += 1
    leaf_m = _mat("M_Ivy", hx("#4F8A3C"), rough=0.7)
    leaves = []
    for strand, (x0, len_) in enumerate(((-1.05, 0.9), (-0.92, 0.6), (-0.80, 1.1), (1.20, 0.7), (1.32, 1.0))):
        n = int(len_ / 0.07)
        for i in range(n):
            z = 2.70 - i * 0.07
            x = x0 + 0.03 * math.sin(i * 1.3 + strand)
            leaves.append(_leaf((x, 1.12, z), 0.045, (90, (i * 47 + strand * 30) % 360, (i * 33) % 50 - 25)))
    _mesh("Ivy_Leaves", leaves, leaf_m, room)
    neon = _mat("M_Neon_Pink", hx("#FF4FB0"), emit=6.0)
    _mesh("Neon_Strips", [_box((-1.18, 1.14, 1.85), (0.025, 0.02, 1.5)), _box((1.18, 1.14, 1.85), (0.025, 0.02, 1.5)),
                          ], neon, room)
    # open sky above the board (reference): the wall and window frame stop at the window top,
    # and the window's dark grid carries on up into the sky
    for name in ("Wall", "Window_Frame"):
        ob = bpy.data.objects.get(name)
        if ob:
            mw, inv = ob.matrix_world, ob.matrix_world.inverted()
            for v in ob.data.vertices:
                w = mw @ v.co
                if w.z > 2.74:
                    v.co = inv @ Vector((w.x, w.y, 2.74))
                elif 0.85 < w.z < 1.08:                       # window runs down to the desk: city behind it, no brown wall
                    v.co = inv @ Vector((w.x, w.y, w.z - 0.55))
    def _flat_dark(m, col):                                   # unlit dark navy: warm room light can't turn it brown
        b = m.node_tree.nodes.get("Principled BSDF") if m and m.use_nodes else None
        if b:
            b.inputs["Base Color"].default_value = (0, 0, 0, 1)
            b.inputs["Specular IOR Level" if "Specular IOR Level" in b.inputs else "Specular"].default_value = 0.0
            for n in ("Emission Color", "Emission"):
                if n in b.inputs:
                    b.inputs[n].default_value = (*hx(col), 1)
                    break
            b.inputs["Emission Strength"].default_value = 1.0
    grid_m = _mat("M_Window_Grid", hx("#101425"), rough=1.0)
    _flat_dark(grid_m, "#101425")
    _flat_dark(bpy.data.materials.get("M_WindowFrame"), "#101425")
    _flat_dark(bpy.data.materials.get("M_Wall"), "#0B0D18")
    _mesh("Window_Grid_Up", [_box((x, 1.30, 3.45), (0.04, 0.04, 1.45)) for x in (-1.12, 0.0, 1.12)] +
                            [_box((0.0, 1.30, 2.74), (2.30, 0.06, 0.06)), _box((0.0, 1.30, 3.55), (2.30, 0.06, 0.05))],
          grid_m, room)

    # city right behind the board, seen through the window: dark towers with lit windows
    tower = _mat("M_City_Tower", (0.035, 0.03, 0.06), rough=0.9)
    warm = _mat("M_City_Window_Warm", (1.0, 0.70, 0.35), emit=5.0)
    cool = _mat("M_City_Window_Cool", (0.55, 0.80, 1.0), emit=4.0)
    blds, win_w, win_c = [], [], []
    for k, (x, w, h) in enumerate(((-0.95, 0.42, 1.95), (-0.48, 0.36, 2.25), (-0.05, 0.48, 1.80), (0.42, 0.34, 2.10), (0.85, 0.40, 1.70))):
        y = 2.05 + 0.15 * (k % 2)
        blds.append(_box((x, y, h / 2), (w, 0.30, h)))
        for r in range(int((h - 1.0) / 0.12)):
            for c in range(int(w / 0.09)):
                if (k * 7 + r * 3 + c * 5) % 4 == 0:
                    zz = 1.05 + r * 0.12
                    xx = x - w / 2 + 0.06 + c * 0.09
                    (win_c if (k + r + c) % 7 == 0 else win_w).append(_box((xx, y - 0.16, zz), (0.045, 0.01, 0.06)))
    _mesh("City_BehindBoard", blds, tower, room)
    if win_w:
        _mesh("City_BehindBoard_WinWarm", win_w, warm, room)
    if win_c:
        _mesh("City_BehindBoard_WinCool", win_c, cool, room)

    # 6. Lighting
    for name in ("Fill_MonitorGlow", "Practical_DeskLamp"):
        o = bpy.data.objects.get(name)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    lc = lights or room
    _area("Neon_PinkSpill_L", lc, (-1.10, 0.95, 1.9), (-0.4, 0.0, 1.2), hx("#FF4FB0"), 25, 0.4)
    _area("Neon_PinkSpill_R", lc, (1.10, 0.95, 1.9), (0.8, 0.0, 1.2), hx("#FF4FB0"), 22, 0.4)
    sd = bpy.data.lights.get("Board_Spot") or bpy.data.lights.new("Board_Spot", "SPOT")   # soft pool of light on the board (reference)
    sd.color, sd.energy, sd.spot_size, sd.spot_blend, sd.shadow_soft_size = (0.93, 0.96, 1.0), 1000, math.radians(62), 1.0, 0.25
    so = bpy.data.objects.new("Board_Spot", sd); lc.objects.link(so)
    so.location = (BOARD.x, BOARD.y - 1.30, BOARD.z + 0.55)
    so.rotation_euler = (Vector((BOARD.x, BOARD.y, BOARD.z + 0.08)) - so.location).to_track_quat("-Z", "Y").to_euler()
    _area("Board_Fill", lc, (-0.10, -0.80, 2.30), tuple(BOARD), (1.0, 1.0, 1.0), 40, 1.0)   # neutral: white board, cool grey frame
    _area("Room_Fill", lc, (0.6, -2.0, 1.2), (0.3, 0.2, 0.6), (0.85, 0.80, 1.0), 30, 2.0)
    k = bpy.data.objects.get("Key_MayaWarm")
    head = MAYA + Vector((0, 0, 1.36))
    if k:
        k.location = head + Vector((-0.55, -0.55, 0.30))
        k.rotation_euler = (head - k.location).to_track_quat("-Z", "Y").to_euler()
    claude = Vector((PODIUM.x, PODIUM.y, top + 0.12))
    rim = bpy.data.objects.get("Rim_MascotWarm")
    if rim:
        rim.location = claude + Vector((0.35, 0.35, 0.40))
        rim.rotation_euler = (claude - rim.location).to_track_quat("-Z", "Y").to_euler()
    key = bpy.data.objects.get("Key_DeskWarm")
    if key:
        key.location = (0.2, -1.4, 2.0)
        key.rotation_euler = (Vector((-0.2, 0.2, 1.0)) - key.location).to_track_quat("-Z", "Y").to_euler()

    # 7. Cameras (four shots, like the reference): wide, board, Claude, Maya
    if "Cam_Board" not in bpy.data.objects:
        cd = bpy.data.cameras.new("Cam_Board")
        cb = bpy.data.objects.new("Cam_Board", cd)
        (bpy.data.collections.get("Cameras") or sc.collection).objects.link(cb)
        cd.sensor_fit = bpy.data.objects["Cam_Wide"].data.sensor_fit
    # reference framing: front-on, board big and high, Claude bottom-left pointing up, Maya bottom-right
    _aim_cam("Cam_Wide", (0.08, -5.0, 1.85), (0.05, 0.30, 1.60), 60, 8.0)     # far + long lens: big board high, sky above, both in frame
    _aim_cam("Cam_Board", (-0.10, -3.7, 1.66), (-0.08, 0.30, 1.56), 47, 8.0)   # board big, Claude + books whole under it, Maya at the edge
    _aim_cam("Cam_Mascot", claude + Vector((0.33, -1.06, 0.10)), claude + Vector((0.02, 0.0, 0.07)), 44, 2.2,
             focus=bpy.data.objects.get("Mascot_FocusTarget"))                 # Claude centred, books below, stick up-right
    _aim_cam("Cam_Human", (-0.02, -2.30, 1.31), (-0.06, -0.04, 1.33), 29, 6.0,
             focus=bpy.data.objects.get("Human_FocusTarget"))                  # two-shot (reference): Maya near on the right looking at Claude on his books


apply_classroom_set()
