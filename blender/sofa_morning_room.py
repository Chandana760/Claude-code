"""Morning sofa set (--set sofa_morning): the standard sofa living room in daylight.

Builds the night sofa set (sofa_room.py), then turns it into a sunny morning:
  - warm cream walls with a white skirting board, sunlit through a window in the left wall
    (a sun lamp shining through the window opening throws a soft window patch over the sofa)
  - pale sky world for cool ambient fill, the side lamp switched off
  - new props: wall clock (just past eight), coffee mug, small succulent on the coffee table,
    a tall potted plant beside the sofa, a folded cushion
  - Codex on the coffee table to the right of Claude (blender/codex_mascot.py)
Maya, her pose, hair, dress and hands, and Claude are exactly as in the sofa set.
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
_g = {"__name__": "__main__", "__file__": os.path.join(HERE, "sofa_room.py")}
exec(compile(open(_g["__file__"]).read(), _g["__file__"], "exec"), _g)
_mat, _mesh, _box, _ico, _area, hx = (_g[n] for n in ("_mat", "_mesh", "_box", "_ico", "_area", "hx"))
MASCOT, HEAD = _g["MASCOT"], _g["HEAD"]
R = math.radians

CLAUDE = Vector((-0.12, -0.40, 0.47))   # Claude a little right/forward of the night spot: clear of her resting hand
CODEX = Vector((0.18, -0.38, 0.47))     # on the coffee table, right of Claude
SUN_TO = Vector((-0.80, 1.35, 1.20))                       # window patch on the back wall behind her
SUN_FROM = SUN_TO - 2.0 * Vector((1.4, 1.35, -0.30))      # low morning sun through the left-wall window


def _cyl(loc, r, d, seg=16, r2=None):
    return lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r,
                                            radius2=r if r2 is None else r2, depth=d,
                                            matrix=Matrix.Translation(loc))


def apply_morning():
    sc = bpy.context.scene
    sc["set"] = "sofa"                    # same acting/hair rules as the sofa set
    room = bpy.data.collections["Background"]
    lights = bpy.data.collections.get("Lighting") or room

    # 1. Walls: warm cream, white skirting, a window opening in the left wall
    for n in ("Room_Walls",):
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    wall = _mat("M_Room_Wall", hx("#E2CFB6"), rough=0.9)
    WY0, WY1, WZ0, WZ1 = -0.55, 0.55, 0.85, 2.15       # window opening (left wall, x = -2.2)
    _mesh("Room_Walls", [_box((0, 1.35, 1.6), (8, 0.1, 3.2)),
                         _box((-2.2, (-3 + WY0) / 2, 1.6), (0.1, WY0 + 3, 3.2)),
                         _box((-2.2, (WY1 + 3) / 2, 1.6), (0.1, 3 - WY1, 3.2)),
                         _box((-2.2, (WY0 + WY1) / 2, WZ0 / 2), (0.1, WY1 - WY0, WZ0)),
                         _box((-2.2, (WY0 + WY1) / 2, (WZ1 + 3.2) / 2), (0.1, WY1 - WY0, 3.2 - WZ1))], wall, room)
    white = _mat("M_Trim_White", hx("#F2EEE6"), rough=0.6)
    _mesh("Room_Skirting", [_box((0, 1.295, 0.06), (8, 0.02, 0.12)), _box((-2.145, 0, 0.06), (0.02, 6, 0.12))], white, room)
    ym = (WY0 + WY1) / 2
    _mesh("Window_Frame", [_box((-2.2, ym, WZ0), (0.14, WY1 - WY0 + 0.08, 0.05)),
                           _box((-2.2, ym, WZ1), (0.14, WY1 - WY0 + 0.08, 0.05)),
                           _box((-2.2, WY0, (WZ0 + WZ1) / 2), (0.14, 0.05, WZ1 - WZ0)),
                           _box((-2.2, WY1, (WZ0 + WZ1) / 2), (0.14, 0.05, WZ1 - WZ0)),
                           _box((-2.2, ym, (WZ0 + WZ1) / 2), (0.06, 0.035, WZ1 - WZ0)),        # mullion
                           _box((-2.2, ym, WZ0 + 0.62 * (WZ1 - WZ0)), (0.06, WY1 - WY0, 0.035))],  # transom
          white, room)
    sky = _mat("M_Window_Sky", hx("#CFE6F5"), emit=1.2)
    _mesh("Window_Sky", [_box((-3.6, ym, 1.6), (0.02, 6, 4))], sky, room)
    for o in (bpy.data.objects["Window_Sky"],):
        o.visible_shadow = False
        o.visible_diffuse = False                       # glows in the window only, lighting comes from the sun
    # sheer curtains each side of the window
    curtain = _mat("M_Curtain_Sheer", hx("#F4EDE0"), rough=0.95)
    _mesh("Curtains", [_box((-2.12, WY0 - 0.16, 1.55), (0.04, 0.26, 1.9), bevel=0.01),
                       _box((-2.12, WY1 + 0.16, 1.55), (0.04, 0.26, 1.9), bevel=0.01)], curtain, room)

    # 2. Side lamp off (cream fabric shade, no light, no lamp bounce)
    shade = _mat("M_LampShade_Glow", hx("#EDE3D2"), rough=0.9)
    next(n for n in shade.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = 0.0
    for n in ("Lamp_BehindArmrest", "Glow_LampBounce"):
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)

    # 3. New props
    # wall clock above the sofa, hands at ten past eight
    cx, cz = -0.10, 1.78
    rim = _mat("M_Clock_Rim", hx("#3A3F44"), rough=0.5)
    face = _mat("M_Clock_Face", hx("#F7F3EA"), rough=0.7)
    clock = lambda loc, r, d: (lambda bm: bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=32, radius1=r, radius2=r, depth=d,
        matrix=Matrix.Translation(loc) @ Matrix.Rotation(R(90), 4, "X")))
    _mesh("Clock_Rim", [clock((cx, 1.285, cz), 0.16, 0.035)], rim, room)
    _mesh("Clock_Face", [clock((cx, 1.265, cz), 0.142, 0.012)], face, room)

    def hand(length, width, ang):
        a = R(ang)
        mid = Vector((cx + math.sin(a) * length / 2, 1.255, cz + math.cos(a) * length / 2))
        return _box(tuple(mid), (width, 0.006, length), rot=(0, ang, 0))
    _mesh("Clock_Hands", [hand(0.075, 0.014, 245), hand(0.115, 0.009, 60), _box((cx, 1.252, cz), (0.018, 0.006, 0.018))],
          rim, room)
    for i in range(12):
        a = R(i * 30)
        tick = 0.022 if i % 3 == 0 else 0.012
        _mesh(f"Clock_Tick{i}", [_box((cx + math.sin(a) * 0.12, 1.257, cz + math.cos(a) * 0.12), (0.008, 0.004, tick),
                                      rot=(0, i * 30, 0))], rim, room)

    # coffee mug on the coffee table (right end, in front of the book)
    mug = _mat("M_Mug", hx("#E9A23B"), rough=0.45)
    MX, MY, TOP = 0.43, -0.46, 0.465
    _mesh("Mug", [_cyl((MX, MY, TOP + 0.045), 0.032, 0.09, 20)], mug, room)
    hm = bpy.data.meshes.new("Mug_Handle")
    tor = bpy.data.objects.new("Mug_Handle", hm)
    room.objects.link(tor)
    bm = bmesh.new()
    n_seg, n_ring, Rr, r = 16, 6, 0.022, 0.0065
    verts = []
    for i in range(n_seg):
        u = 2 * math.pi * i / n_seg
        ring = []
        for j in range(n_ring):
            v = 2 * math.pi * j / n_ring
            ring.append(bm.verts.new(((Rr + r * math.cos(v)) * math.cos(u), r * math.sin(v), (Rr + r * math.cos(v)) * math.sin(u))))
        verts.append(ring)
    for i in range(n_seg):
        for j in range(n_ring):
            bm.faces.new((verts[i][j], verts[(i + 1) % n_seg][j], verts[(i + 1) % n_seg][(j + 1) % n_ring], verts[i][(j + 1) % n_ring]))
    bm.to_mesh(hm)
    bm.free()
    tor.location = (MX + 0.034, MY, TOP + 0.045)
    tor.scale = (0.75, 1, 1)
    tor.data.materials.append(mug)
    _mesh("Mug_Coffee", [_cyl((MX, MY, TOP + 0.082), 0.028, 0.006, 20)], _mat("M_Coffee", hx("#3B2215"), rough=0.25), room)

    # little succulent in a terracotta pot (left end of the table, behind Claude)
    pot = _mat("M_Pot_Terracotta", hx("#C0643C"), rough=0.8)
    leaf = _mat("M_Leaf_Green", hx("#5E9A5A"), rough=0.7)
    PX, PY = -0.46, -0.17
    _mesh("Succulent_Pot", [_cyl((PX, PY, TOP + 0.035), 0.045, 0.07, 10, r2=0.052)], pot, room)
    _mesh("Succulent", [_ico((PX + 0.03 * math.cos(R(a)), PY + 0.03 * math.sin(R(a)), TOP + 0.085), 0.03,
                             scale=(0.55, 0.55, 1.2), sub=1, rot=(28 * math.sin(R(a)), -28 * math.cos(R(a)), 0))
                        for a in range(0, 360, 60)] + [_ico((PX, PY, TOP + 0.095), 0.028, scale=(0.6, 0.6, 1.3), sub=1)],
          leaf, room)

    # tall potted plant to the right of the sofa
    big_pot = _mat("M_Pot_Cream", hx("#EFE7DA"), rough=0.6)
    BX, BY = 1.42, 0.98
    _mesh("Plant_Pot", [_cyl((BX, BY, 0.20), 0.17, 0.40, 14, r2=0.20)], big_pot, room)
    _mesh("Plant_Stems", [_cyl((BX + dx, BY + dy, 0.40 + h / 2), 0.012, h, 6)
                          for dx, dy, h in ((0, 0, 0.75), (0.06, -0.03, 0.55), (-0.07, 0.02, 0.62))],
          _mat("M_Stem", hx("#4E6E3A")), room)
    leaves = []
    for i, (h, a, s) in enumerate(((1.18, 20, 1.0), (1.05, 140, 0.9), (0.98, 260, 0.95), (0.90, 330, 0.85),
                                   (1.12, 210, 0.8), (0.85, 80, 0.85), (1.25, 300, 0.75))):
        ar = R(a)
        leaves.append(_ico((BX + 0.16 * math.cos(ar), BY + 0.16 * math.sin(ar), h), 0.13 * s,
                           scale=(1.0, 0.45, 0.12), sub=1, rot=(25, 0, a)))
    _mesh("Plant_Leaves", leaves, _mat("M_Plant_Leaf", hx("#3F7F4E"), rough=0.7), room)

    # mustard cushion at the right end of the sofa (morning colour accent)
    _mesh("Cushion_Mustard", [_box((0.74, 0.88, 0.62), (0.36, 0.14, 0.34), bevel=0.05, rot=(-12, 0, -8))],
          _mat("M_Cushion_Mustard", hx("#D9A53A"), rough=0.85), room)

    # 4. Codex on the coffee table, a little turned to the camera side
    gx = {"__name__": "codex", "__file__": os.path.join(HERE, "codex_mascot.py")}
    exec(compile(open(gx["__file__"]).read(), gx["__file__"], "exec"), gx)
    croot, _focus = gx["build_codex"](room, location=tuple(CODEX), rot_z=8)
    gx["add_codex_bloom"](sc, threshold=1.6)            # only the glowing glyph blooms in daylight
    claude = bpy.data.objects["Mascot_Root"]
    claude.location, claude.rotation_euler = CLAUDE, (0, 0, R(4))   # Claude faces the room
    book = bpy.data.objects.get("Table_Book")
    if book:                                            # book slides back to make room for Codex
        for v in book.data.vertices:
            v.co += Vector((0.06, 0.12, 0))
    rim = bpy.data.objects.get("Rim_MascotWarm")
    if rim:
        tgt = CLAUDE + Vector((0, 0, 0.1))
        rim.location = tgt + Vector((0.35, 0.35, 0.40))
        rim.rotation_euler = (tgt - rim.location).to_track_quat("-Z", "Y").to_euler()

    # 5. Daylight
    for n in ("Key_SoftWarm", "Fill_RoomCool", "Rim_HairWarm"):
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    sd = bpy.data.lights.new("Sun_Morning", "SUN")
    sd.energy, sd.color, sd.angle = 6.0, (1.0, 0.86, 0.68), R(1.5)
    sun = bpy.data.objects.new("Sun_Morning", sd)
    lights.objects.link(sun)
    sun.location = SUN_FROM
    sun.rotation_euler = (SUN_TO - SUN_FROM).to_track_quat("-Z", "Y").to_euler()
    # soft daylight bounce from the window side and the room, no hard shadows
    _area("Fill_Daylight", lights, (-1.2, -1.8, 1.9), (-0.2, 0.4, 0.6), hx("#F3F1EC"), 260, 2.5)
    _area("Fill_WindowSoft", lights, (-1.9, 0.0, 1.5), (-0.3, 0.3, 0.6), hx("#DDEBF7"), 120, 1.2)
    _area("Rim_HairMorning", lights, (-0.85, 1.05, 1.25), tuple(HEAD), hx("#FFE9CF"), 14, 0.6)
    _area("Fill_CodexFront", lights, tuple(CODEX + Vector((0.25, -0.55, 0.30))), tuple(CODEX + Vector((0, 0, 0.1))),
          hx("#F4F1FF"), 4, 0.4)
    world = sc.world
    if world and world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg:
            bg.inputs["Color"].default_value = (*hx("#BFD3E6"), 1)
            bg.inputs["Strength"].default_value = 0.35
    sc.view_settings.exposure = -0.6


apply_morning()
