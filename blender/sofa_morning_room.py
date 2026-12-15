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
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
_g = {"__name__": "__main__", "__file__": os.path.join(HERE, "sofa_room.py")}
# Morning pose (reference): lying on her side, cheek resting on her cream pillow across the armrest, face tilted
# ~20 deg and looking down at Claude and Codex on the coffee table. Her lavender blanket is drawn up over her
# shoulder, hands tucked away (rest_on_pillow). Same Maya, new pose.
POSE = [
    ("HEAD = Vector((-0.70, 0.62, 0.974))", "HEAD = Vector((-0.68, 0.60, 0.96))"),      # head over the armrest end
    ("TILT = -55 ", "TILT = -70 "),                                                      # body slopes down onto the seat
    ('sc["head_pose_offset"] = (R(12), 0.0, 0.0)', 'sc["head_pose_offset"] = (R(0), R(56), R(2))'),   # face ~20 deg tilt
    ("MASCOT = Vector((-0.24, -0.34, 0.47))", "MASCOT = Vector((-0.72, -0.35, 0.4675))"),
    ("normalized() * 0.008", "normalized() * 0.0"),      # gaze is set after the head tilt (apply_morning)
    # arms under her blanket: lower arm tucked in against her chest, upper arm resting forward and down so only a
    # little of the sleeve shows before it disappears under the blanket (no hands in frame)
    ("""    low_arm = [sleeve_tube([(-0.21, -0.03, 1.05), (-0.24, -0.12, 0.97), (-0.23, -0.19, 0.92)], 0.088, 0.08),
               _ico((-0.23, -0.195, 0.915), 0.082, sub=2),
               sleeve_tube([(-0.235, -0.21, 0.915), (-0.225, -0.26, 0.89), (-0.21, -0.29, 0.875)], 0.074, 0.066)]""",
     """    low_arm = [sleeve_tube([(-0.21, -0.03, 1.05), (-0.27, -0.14, 1.08), (-0.27, -0.16, 1.19),
                            (-0.245, -0.13, 1.27)], 0.086, 0.066)]"""),   # forearm up to her face, hand under her cheek
    ("""    _rebuild("Human_Hands", [_ico((0.255, -0.09, 0.765), 0.044, scale=(1.1, 0.9, 0.85), sub=2),
                             _ico((-0.20, -0.325, 0.865), 0.044, scale=(1.1, 0.9, 0.85), sub=2)])""",
     """    _rebuild("Human_Hands", [_ico((0.19, -0.15, 0.71), 0.044, scale=(1.1, 0.9, 0.85), sub=2),
                             _ico((-0.225, -0.10, 1.34), 0.055, scale=(0.42, 1.05, 1.3), sub=2)])"""),   # flat palm under her cheek   # forward under her chin, hand under the pillow
    ("""    top_arm = [sleeve_tube([(0.22, -0.01, 1.06), (0.26, -0.04, 0.96), (0.27, -0.06, 0.87),
                            (0.26, -0.08, 0.80)], 0.086, 0.07)]""",
     """    top_arm = [sleeve_tube([(0.22, -0.01, 1.06), (0.25, -0.05, 0.96), (0.24, -0.09, 0.86),
                            (0.20, -0.13, 0.76)], 0.084, 0.07)]"""),      # lying smoothly along her side, hand under the blanket at her hip
]
_src = open(_g["__file__"]).read()
for _a, _b in POSE:
    assert _a in _src, _a
    _src = _src.replace(_a, _b)
exec(compile(_src, _g["__file__"], "exec"), _g)
_mat, _mesh, _box, _ico, _area, hx = (_g[n] for n in ("_mat", "_mesh", "_box", "_ico", "_area", "hx"))
MASCOT, HEAD = _g["MASCOT"], _g["HEAD"]
R = math.radians

TABLE_DX = -0.40                        # coffee table slides left so the mascots sit right below her (reference)
CLAUDE = Vector((-0.72, -0.35, 0.4675))   # Claude below-left of her face (reference)
CODEX = Vector((-0.26, -0.35, 0.4675))    # Codex below her shoulder, a clear gap between them (reference)
PILLOW_TILT = 20                        # her cream pillow, plumped, lying across the armrest and the seat corner
MID_MASCOTS = (CLAUDE + CODEX) / 2 + Vector((0, 0, 0.10))   # where she looks
SUN_TO = Vector((-0.80, 1.35, 1.20))                       # window patch on the back wall behind her
SUN_FROM = SUN_TO - 2.0 * Vector((1.4, 1.35, -0.30))      # low morning sun through the left-wall window


def _cyl(loc, r, d, seg=16, r2=None):
    return lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r,
                                            radius2=r if r2 is None else r2, depth=d,
                                            matrix=Matrix.Translation(loc))


def _resting_head(sc):
    """Put the head in the resting pose animate gives it (rotation + head_pose_offset); returns the old rotation."""
    head = bpy.data.objects["Human_Head"]
    r0 = head.rotation_euler.copy()
    po = tuple(sc.get("head_pose_offset", (0, 0, 0)))
    head.rotation_euler = (r0.x + 0.07 + po[0], r0.y + 0.06 + po[1], r0.z - 0.12 + po[2])
    bpy.context.view_layer.update()
    return r0


def _throw_mat():
    """Her lavender throw as a cosy chunky knit: lavender ribs (bump) with a cream border stripe near the hems."""
    m = bpy.data.materials.new("M_Throw_Knit")
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Roughness"].default_value = 0.95
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    # border stripes across the throw near its foot end
    band = nt.nodes.new("ShaderNodeMath"); band.operation = "SINE"
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 26.0
    nt.links.new(sep.outputs["X"], mul.inputs[0]); nt.links.new(mul.outputs[0], band.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.6
    nt.links.new(band.outputs[0], gt.inputs[0])
    zone = nt.nodes.new("ShaderNodeMath"); zone.operation = "GREATER_THAN"; zone.inputs[1].default_value = 0.62
    nt.links.new(sep.outputs["X"], zone.inputs[0])
    both = nt.nodes.new("ShaderNodeMath"); both.operation = "MULTIPLY"
    nt.links.new(gt.outputs[0], both.inputs[0]); nt.links.new(zone.outputs[0], both.inputs[1])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*hx("#8A78A0"), 1)
    mix.inputs[7].default_value = (*hx("#EDE3D2"), 1)
    nt.links.new(both.outputs[0], mix.inputs[0])
    nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
    # chunky knit ribs
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 60.0
    wave.inputs["Distortion"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.0      # smooth fabric: the rib bump flickered like tears5
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return m


def drape(room, x0, waist, x1=1.04, y0=0.18, y1=0.90, loft=0.05, slant=0.20, over=None, mat=None):
    """Her lavender throw (sofa set colour and fabric), dropped as cloth onto her body, hidden legs, pillow and seat,
    relaxed so it hugs her shape and hangs over the seat front; kept in front of the backrest; thick and soft."""
    from mathutils.bvhtree import BVHTree
    SEAT = _g["SEAT_TOP"]
    mat = _mat("M_Blanket_Lavender", hx("#7D6B91"), rough=0.85)
    # hidden hips and bent knees under the blanket: one long rounded mound from her shoulder to her feet
    hip = Vector((waist.x + 0.18, waist.y - 0.02, SEAT + 0.22))      # lying flat: hip, bent knees, feet
    knee = Vector((0.40, waist.y - 0.18, SEAT + 0.17))
    feet = Vector((0.84, waist.y - 0.06, SEAT + 0.10))
    legs = _mesh("Blanket_LegsProxy", [_g["sleeve_tube"]([tuple(hip), tuple(knee), tuple(feet)], 0.19, 0.10),
                                       _ico(tuple(hip), 1.0, scale=(0.26, 0.24, 0.22))], mat, room)
    legs.hide_render = legs.hide_viewport = True
    bpy.context.view_layer.update()
    verts, polys = [], []
    for n in over or ("Blanket_LegsProxy", "Sofa", "Blanket_BodyProxy", "Human_Torso", "Room_Floor"):   # over her arms and shoulder
        o = bpy.data.objects[n]
        off = len(verts)
        verts += [o.matrix_world @ v.co for v in o.data.vertices]
        polys += [[off + i for i in p.vertices] for p in o.data.polygons]
    bvh = BVHTree.FromPolygons(verts, polys)
    nx, ny = 48, 30
    xs = lambda j: x0 + slant * (1 - j / ny) ** 2          # top edge runs diagonally over her shoulder (front low, back further down her side)
    fz = [[0.0] * (nx + 1) for _ in range(ny + 1)]
    for j in range(ny + 1):
        for i in range(nx + 1):
            hit = bvh.ray_cast(Vector((xs(j) + (x1 - xs(j)) * i / nx, y0 + (y1 - y0) * j / ny, 2.0)), Vector((0, 0, -1)))
            fz[j][i] = (hit[0].z if hit[0] else 0.0) + loft
    Z = [row[:] for row in fz]
    for it in range(220):
        N = [row[:] for row in Z]
        for j in range(ny + 1):
            for i in range(nx + 1):
                nb = [Z[jj][ii] for jj, ii in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)) if 0 <= jj <= ny and 0 <= ii <= nx]
                yj = y0 + (y1 - y0) * j / ny                # taut over her (shoulder, hip, knees), hangs at the front
                N[j][i] = max(fz[j][i], sum(nb) / len(nb) - 0.00025 - 0.004 * max(0.0, (0.46 - yj) / 0.28))
        Z = N

    def sheet(bm):
        g = []
        for j in range(ny + 1):
            row = []
            for i in range(nx + 1):
                u, v = i / nx, j / ny
                y = y0 + (y1 - y0) * v
                fold = 0.016 * math.sin(2 * math.pi * (1.7 * u + 0.6 * v))
                fold += 0.03 * math.sin(2 * math.pi * 1.3 * u + 0.4) * math.sin(math.pi * v) ** 2   # soft puffy lumps
                if y < 0.40:
                    fold += 0.02 * (0.40 - y) / 0.22 * math.sin(2 * math.pi * 4.0 * u + 0.8)
                z = max(fz[j][i], Z[j][i] + fold)
                if i < 2:
                    z -= 0.018 / (i + 1)          # soft rounded top edge
                row.append(bm.verts.new((xs(j) + (x1 - xs(j)) * u, y, z)))
            g.append(row)
        for j in range(ny):
            for i in range(nx):
                bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
    ob = _mesh("Blanket", [sheet], mat or _throw_mat(), room)
    # soft fabric lumps and folds everywhere (also on the steep front, where height-only folds do not show)
    for p in ob.data.polygons:
        p.use_smooth = True                               # soft fabric, not faceted sheet
    wt = bpy.data.textures.new("Blanket_DrapeFolds", "WOOD")     # soft vertical drape folds down the front
    wt.wood_type, wt.noise_basis_2, wt.noise_scale, wt.turbulence = "BANDNOISE", "SIN", 0.5, 3.0
    fd = ob.modifiers.new("DrapeFolds", "DISPLACE")
    fd.texture, fd.strength, fd.mid_level, fd.texture_coords = wt, 0.05, 0.5, "GLOBAL"
    tex = bpy.data.textures.new("Blanket_Folds", "CLOUDS")
    tex.noise_scale, tex.noise_depth = 0.26, 1
    disp = ob.modifiers.new("Folds", "DISPLACE")
    disp.texture, disp.strength, disp.mid_level, disp.texture_coords = tex, 0.10, 0.2, "GLOBAL"   # lumps puff outward only
    # smooth hem: no fold noise along the top edge (it made the edge zig-zag), full folds 15 cm in
    vg = ob.vertex_groups.new(name="Folds")
    for v in ob.data.vertices:
        e = x0 + slant * (1 - min(1.0, max(0.0, (v.co.y - y0) / (y1 - y0)))) ** 2
        vg.add([v.index], max(0.0, min(1.0, (v.co.x - e - 0.02) / 0.15)), "REPLACE")
    fd.vertex_group = disp.vertex_group = "Folds"
    sol = ob.modifiers.new("Thickness", "SOLIDIFY")
    sol.thickness, sol.offset = 0.07, -1.0
    bev = ob.modifiers.new("SoftEdges", "BEVEL")          # rounded, soft hems all round: no cut sheet edge
    bev.width, bev.segments, bev.limit_method = 0.03, 3, "ANGLE"
    return ob


def duvet(room, x0, waist):
    """Her lavender blanket as a thick, puffy low-poly duvet (reference): soft rounded lumps over her chest, hip,
    knees and feet, flat-shaded facets, front rolling down over the seat edge. Her shoulder stays out."""
    mat = _mat("M_Blanket_Lavender", hx("#7D6B91"), rough=0.85)
    S = _g["SEAT_TOP"]
    y = waist.y - 0.02
    lumps = [((x0 + 0.22, y - 0.02, S + 0.34), (0.26, 0.30, 0.24)),      # chest, under her shoulder
             ((x0 + 0.52, y - 0.05, S + 0.36), (0.38, 0.36, 0.32)),      # hip: the big round roll
             ((x0 + 0.98, y - 0.10, S + 0.26), (0.36, 0.34, 0.24)),      # knees and feet: a lower, longer lump
             ((x0 + 0.66, y - 0.30, S + 0.08), (0.62, 0.13, 0.15))]      # front edge rolling over the seat
    ob = _mesh("Blanket", [_ico(c, 1.0, scale=r, sub=2) for c, r in lumps], mat, room)
    for p in ob.data.polygons:
        p.use_smooth = False
    tex = bpy.data.textures.new("Duvet_Puff", "CLOUDS")
    tex.noise_scale = 0.22
    d = ob.modifiers.new("Puff", "DISPLACE")              # soft irregular puffs, not perfect spheres
    d.texture, d.strength, d.mid_level, d.texture_coords = tex, 0.06, 0.5, "GLOBAL"
    return ob


def _cushion(c, half, tilt, n=18):
    """A neat flat cushion: plump in the middle, thin pinched seams round the edge (reference pillow)."""
    mtx = Matrix.LocRotScale(Vector(c), Euler((0, R(tilt), 0)), Vector(half))

    def build(bm):
        grids = []
        for side in (1, -1):
            g = []
            for j in range(n + 1):
                row = []
                for i in range(n + 1):
                    u, v = -1 + 2 * i / n, -1 + 2 * j / n
                    f = max(0.0, (1 - u * u) * (1 - v * v)) ** 0.55
                    row.append(bm.verts.new(mtx @ Vector((u * (1 - 0.06 * v * v), v * (1 - 0.06 * u * u), side * (0.12 + 0.88 * f)))))
                g.append(row)
            for j in range(n):
                for i in range(n):
                    q = (g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i])
                    bm.faces.new(q if side > 0 else q[::-1])
            grids.append(g)
        # close the seam all round
        t, b = grids
        ring = [(0, i) for i in range(n)] + [(j, n) for j in range(n)] + [(n, i) for i in range(n, 0, -1)] + [(j, 0) for j in range(n, 0, -1)]
        for k in range(len(ring)):
            (j0, i0), (j1, i1) = ring[k], ring[(k + 1) % len(ring)]
            bm.faces.new((t[j0][i0], b[j0][i0], b[j1][i1], t[j1][i1]))
    return build


def _blanket_mat(xe):
    """Lavender knit with two cream stripes near the blanket's top edge (object x from xe)."""
    m = bpy.data.materials.new("M_Blanket_Knit")
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Roughness"].default_value = 0.95
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    def band(a, b):
        lo = nt.nodes.new("ShaderNodeMath"); lo.operation = "GREATER_THAN"; lo.inputs[1].default_value = xe + a
        hi = nt.nodes.new("ShaderNodeMath"); hi.operation = "LESS_THAN"; hi.inputs[1].default_value = xe + b
        nt.links.new(sep.outputs["X"], lo.inputs[0]); nt.links.new(sep.outputs["X"], hi.inputs[0])
        mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"
        nt.links.new(lo.outputs[0], mu.inputs[0]); nt.links.new(hi.outputs[0], mu.inputs[1])
        return mu
    b1, b2 = band(9.0, 9.1), band(9.2, 9.3)          # plain lavender (no stripes), like the reference
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
    nt.links.new(b1.outputs[0], add.inputs[0]); nt.links.new(b2.outputs[0], add.inputs[1])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*hx("#8A78C2")[:3], 1)
    mix.inputs[7].default_value = (*hx("#EFE6D6")[:3], 1)
    nt.links.new(add.outputs[0], mix.inputs[0])
    nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
    wave = nt.nodes.new("ShaderNodeTexWave")                 # knit ribs
    wave.inputs["Scale"].default_value = 55.0
    wave.inputs["Distortion"].default_value = 1.5
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.0      # smooth fabric: the rib bump flickered like tears
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return m


def _hem(room, blanket, root, ze=1.00, tube=True):
    """Finish the blanket's top edge: smooth out dents, trim it cleanly across her chest (a plane square to her
    body) and run a soft rolled hem along the cut, so the edge looks stitched, not torn."""
    me = blanket.data
    bm = bmesh.new()
    bm.from_mesh(me)
    for _ in range(6):                                    # soften the creases where the soft shapes join
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    axis = (root.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    co = root.matrix_world @ Vector((0, 0, ze))
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=axis, clear_outer=True)
    rim = [v.co.copy() for v in bm.verts if v.is_boundary]
    bm.to_mesh(me)
    bm.free()
    if not tube or len(rim) < 6:
        print("Hem: rim", len(rim), "points (no tube)")
        return
    ri = root.matrix_world.inverted()
    rim.sort(key=lambda w: math.atan2((ri @ w).x, -(ri @ w).y))
    step = max(1, len(rim) // 40)
    ring = rim[::step]
    ring = ring + ring[:3]                                # closed loop
    _mesh("Blanket_Hem", [_g["sleeve_tube"]([tuple(w) for w in ring], 0.034, 0.034)],
          _mat("M_Blanket_HemLav", hx("#9886BF"), rough=0.9), room, smooth=True)
    print("Hem: rim", len(rim), "points")


def puffy_duvet(room, root):
    """Her lavender blanket as one neat, puffy duvet (reference): a smooth soft mound from just below her
    shoulder over her hip and knees to her feet, rolling down over the seat front; forearms and hands under it."""
    S = _g["SEAT_TOP"]
    P = lambda z: root.matrix_world @ Vector((0, 0, z))
    y0 = root.matrix_world.translation.y
    hand = root.matrix_world @ Vector((0.19, -0.15, 0.71))
    els = [(P(0.86) + Vector((0.02, -0.04, -0.01)), (0.27, 0.31, 0.25)),      # up over her chest to the upper arm (user mark)
           (hand + Vector((0.00, -0.03, 0.00)), (0.18, 0.18, 0.16)),         # over her forearm and hand
           (Vector((P(0.50).x + 0.10, y0 - 0.02, S + 0.22)), (0.40, 0.31, 0.20)),  # hip: a long soft roll
           (Vector((0.52, y0 - 0.08, S + 0.16)), (0.40, 0.31, 0.15)),        # thighs and knees
           (Vector((0.86, y0 - 0.04, S + 0.15)), (0.22, 0.28, 0.15)),        # feet
           (Vector((0.28, y0 - 0.30, S + 0.07)), (0.58, 0.12, 0.10)),        # front rolling over the seat
           # resting on the seat all the way along: no air under her (she lies ON the sofa)
           (Vector(((P(0.95).x + 0.80) / 2, y0 - 0.06, S + 0.04)), ((0.80 - P(0.95).x) / 2 + 0.05, 0.30, 0.10)),
           (Vector((P(0.86).x, y0 - 0.08, S + 0.14)), (0.16, 0.24, 0.16))]   # under her chest, down to the seat
    mb = bpy.data.metaballs.new("DuvetMB")
    mb.resolution = mb.render_resolution = 0.03
    mb.threshold = 0.2
    for c, r in els:
        e = mb.elements.new(type="ELLIPSOID")
        e.co, e.radius = c, 1.35
        e.size_x, e.size_y, e.size_z = r
        e.stiffness = 2.0
    mo = bpy.data.objects.new("DuvetMB", mb)
    room.objects.link(mo)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(mo.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(mo, do_unlink=True)
    mat = _mat("M_Duvet_Lavender", hx("#7C69A8"), rough=0.9)
    me.materials.clear()
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new("Blanket", me)                 # one soft blanket over her (no second layer)
    room.objects.link(ob)
    # soft fabric folds running across the blanket, and gentle lumps
    wt = bpy.data.textures.new("Duvet_Folds", "WOOD")
    wt.wood_type, wt.noise_basis_2, wt.noise_scale, wt.turbulence = "BANDNOISE", "SIN", 0.35, 4.0
    fd = ob.modifiers.new("Folds", "DISPLACE")
    fd.texture, fd.strength, fd.mid_level, fd.texture_coords = wt, 0.02, 0.5, "GLOBAL"
    ct = bpy.data.textures.new("Duvet_Lumps", "CLOUDS")
    ct.noise_scale = 0.3
    # (no lumpy displacement: it pitted the surface with dark specks that read as tears)
    _hem(room, ob, root, tube=False)              # clean trim, no stitched tube (reference: plain thick edge)
    # low-poly faceted duvet like the reference (same flat facets as the characters), with a soft thick edge
    dc = ob.modifiers.new("LowPoly", "DECIMATE")
    dc.ratio = 0.07
    so = ob.modifiers.new("Thick", "SOLIDIFY")
    so.thickness, so.offset, so.use_even_offset, so.use_rim = 0.045, -1.0, True, True
    for p in me.polygons:
        p.use_smooth = False
    # cosy knit blanket look: lavender ribs with a cream border stripe just inside its top edge
    xe = min(v.co.x for v in me.vertices)
    me.materials.clear()
    me.materials.append(_blanket_mat(xe))
    print("Duvet:", len(me.vertices), "verts, edge x", round(xe, 3))
    return ob


def rest_on_pillow(sc, room):
    """Reference pose: her cheek rests on her cream pillow lying across the armrest, the hair on the pillow side
    spreads over the pillow (not cut by it), her hands are tucked away and her blanket is drawn up to her shoulder."""
    head = bpy.data.objects["Human_Head"]
    root = bpy.data.objects["Human_Root"]
    # her pillow: a plump cream cushion lying half on the armrest top and half over the seat, tilted down toward
    # the seat (reference); she rests the side of her head on it. It sits behind her face so her glasses stay clear.
    old = bpy.data.objects.get("Pillow_Cream")
    pmat = old.data.materials[0]
    bpy.data.objects.remove(old, do_unlink=True)
    th = R(PILLOW_TILT)
    ax, nz = Vector((math.cos(th), 0, -math.sin(th))), Vector((math.sin(th), 0, math.cos(th)))
    PR = (0.27, 0.25, 0.105)                                    # neat cushion: just under her head and hand
    pc = Vector((-0.88, HEAD.y + 0.08, 0.68)) + nz * (PR[2] * 0.80) + ax * 0.05 + Vector((0, 0, -0.09))   # lower, in the seat corner: she lies ON the seat   # straddles the armrest's inner top edge
    pmat = _mat("M_Pillow_Cushion", hx("#F4EDE0"), rough=0.8)        # bright cream cushion (reference)
    _mesh("Pillow_Cream", [_cushion(pc, PR, PILLOW_TILT)], pmat, room, smooth=True)
    top = pc + nz * PR[2]
    r0 = _resting_head(sc)
    # lean her head ~18 deg sideways into the pillow (in the camera's view) and a touch down toward the table:
    # the resting angle of the reference. Stored back as head_pose_offset so animate keeps it.
    mw = head.matrix_world.copy()
    c = mw.translation.copy()
    head.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(R(-18), 4, "Y") @ Matrix.Rotation(R(4), 4, "X") \
        @ Matrix.Translation(-c) @ mw
    bpy.context.view_layer.update()
    e = head.rotation_euler
    sc["head_pose_offset"] = (e.x - r0.x - 0.07, e.y - r0.y - 0.06, e.z - r0.z + 0.12)
    hm = bpy.data.objects["Human_HeadMesh"]
    hw = [hm.matrix_world @ v.co for v in hm.data.vertices]
    over = [w for w in hw if abs((w - pc).dot(ax)) < PR[0] * 0.8 and abs(w.y - pc.y) < PR[1] * 0.8]
    d = min(nz.dot(w - top) for w in over) if over else 0.0
    root.location += nz * (-0.012 - d)                        # head rests on her hand on the pillow
    bpy.context.view_layer.update()
    print("Pillow:", tuple(round(x, 3) for x in pc), "head moved", round(-0.02 - d, 3), "verts over pillow", len(over))
    # hair on the pillow side lies on the pillow surface instead of disappearing into it
    head.rotation_euler = r0
    # her lower hand rests on the pillow under her chin; the other is under the blanket
    # her lavender blanket (same throw) dropped over her from the shoulder down, arms underneath
    o = bpy.data.objects.get("Blanket")
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
    puffy_duvet(room, root)


def apply_morning():
    sc = bpy.context.scene
    sc["set"] = "sofa"                    # same acting/hair rules as the sofa set
    room = bpy.data.collections["Background"]
    lights = bpy.data.collections.get("Lighting") or room
    rest_on_pillow(sc, room)

    # 1. Walls: warm cream, white skirting, a window opening in the left wall
    for n in ("Room_Walls",):
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    wall = _mat("M_Room_Wall", hx("#D9C3A5"), rough=0.9)          # warm beige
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

    # 2. New side table + table lamp (off in daylight): round walnut top on tapered legs with a lower shelf,
    #    a ceramic ginger-jar base, brass neck and a linen drum shade with piped rims
    for n in ("Lamp_BehindArmrest", "Glow_LampBounce", "EndTable", "Lamp_Base", "Lamp_Stem", "Lamp_Shade"):
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)

    TX, TY, TOP_E = -1.32, 0.80, 0.58                    # beside the left armrest, clear of her head in every shot
    wood = _mat("M_EndTable_Wood", hx("#3E2A1E"), rough=0.6)
    _mesh("EndTable", [_box((TX, TY, TOP_E - 0.02), (0.42, 0.42, 0.04), bevel=0.006),           # top
                       _box((TX, TY, (TOP_E - 0.04) / 2 + 0.03), (0.38, 0.38, TOP_E - 0.10), bevel=0.004)],  # cabinet
          wood, room)
    _mesh("EndTable_Drawer", [_box((TX, TY - 0.192, TOP_E - 0.12), (0.32, 0.006, 0.10), bevel=0.002),
                              _box((TX, TY - 0.198, TOP_E - 0.12), (0.05, 0.008, 0.012))],
          _mat("M_EndTable_Drawer", hx("#4A3324"), rough=0.55), room)
    # lamp: warm-white ceramic gourd base, brass neck and finial, a tall cream linen drum shade glowing softly
    cer = _mat("M_Lamp_Ceramic", hx("#EDE4D3"), rough=0.35)
    brass = _mat("M_Lamp_Brass", hx("#B8893E"), rough=0.35)
    _mesh("Lamp_Base", [_cyl((TX, TY, TOP_E + 0.012), 0.075, 0.024, 24),
                        _ico((TX, TY, TOP_E + 0.13), 0.11, scale=(1.0, 1.0, 1.0), sub=3)], cer, room, smooth=True)
    _mesh("Lamp_Stem", [_cyl((TX, TY, TOP_E + 0.255), 0.022, 0.05, 16), _cyl((TX, TY, TOP_E + 0.33), 0.008, 0.12, 8),
                        _ico((TX, TY, TOP_E + 0.585), 0.014, sub=2)], brass, room, smooth=True)
    shade = _mat("M_Lamp_Linen", hx("#F3E6CC"), rough=0.95)
    sn = next(n for n in shade.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    sn.inputs["Emission Color"].default_value = (*hx("#FFD9A0"), 1)
    sn.inputs["Emission Strength"].default_value = 0.6          # lamp on: a soft warm glow through the linen
    _mesh("Lamp_Shade", [_cyl((TX, TY, TOP_E + 0.46), 0.17, 0.24, 40, r2=0.15)], shade, room, smooth=True)
    _mesh("Lamp_ShadeTrim", [_cyl((TX, TY, TOP_E + 0.342), 0.172, 0.008, 40), _cyl((TX, TY, TOP_E + 0.578), 0.152, 0.008, 40)],
          brass, room, smooth=True)
    lb = bpy.data.lights.new("Lamp_Morning", "POINT")
    lb.color, lb.energy, lb.shadow_soft_size = (1.0, 0.78, 0.55), 12, 0.12
    lo = bpy.data.objects.new("Lamp_Morning", lb)
    lights.objects.link(lo)
    lo.location = (TX, TY, TOP_E + 0.44)

    # 3. New props
    # wall clock above the sofa, hands at ten past eight
    cx, cz = -1.78, 1.66                                   # clock moved left, out of the caption band in the wide shots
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

    # framed painting above the sofa (our own art: a soft sunrise over hills)
    for n in ("Room_PictureFrame", "Room_Picture"):
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    PX0, PZ0, PW, PH = 0.30, 1.66, 0.72, 0.52           # painting above her end of the sofa
    _mesh("Painting_Frame", [_box((PX0, 1.285, PZ0), (PW + 0.06, 0.03, PH + 0.06), bevel=0.006)],
          _mat("M_Painting_Frame", hx("#8A5A34"), rough=0.6), room)
    _mesh("Painting_Sky", [_box((PX0, 1.268, PZ0), (PW, 0.01, PH))], _mat("M_Paint_Sky", hx("#F2C9A0"), rough=0.9), room)
    disc = lambda loc, r: (lambda bm: bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=24, radius1=r, radius2=r, depth=0.004,
        matrix=Matrix.Translation(loc) @ Matrix.Rotation(R(90), 4, "X")))
    _mesh("Painting_Sun", [disc((PX0 + 0.10, 1.261, PZ0 + 0.02), 0.085)], _mat("M_Paint_Sun", hx("#F29A4A"), rough=0.9), room)
    _mesh("Painting_HillBack", [_box((PX0 - 0.05, 1.258, PZ0 - 0.11), (0.48, 0.004, 0.16), rot=(0, 10, 0))],
          _mat("M_Paint_Hill1", hx("#8DAE8A"), rough=0.9), room)
    _mesh("Painting_HillFront", [_box((PX0 + 0.07, 1.255, PZ0 - 0.15), (0.46, 0.004, 0.12), rot=(0, -6, 0))],
          _mat("M_Paint_Hill2", hx("#4F7F6E"), rough=0.9), room)
    # coffee mug on the coffee table (right end, in front of the book)
    mug = _mat("M_Mug", hx("#E9A23B"), rough=0.45)
    MX, MY, TOP = 0.43 + TABLE_DX, -0.46, 0.465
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

    # little succulent in a terracotta pot
    pot = _mat("M_Pot_Terracotta", hx("#C0643C"), rough=0.8)
    leaf = _mat("M_Leaf_Green", hx("#5E9A5A"), rough=0.7)
    PX, PY = 0.22, -0.20                              # right end of the table, behind the mug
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

    hroot = bpy.data.objects["Human_Root"]
    bpy.context.view_layer.update()

    # eyes on Claude and Codex: dot pupils nudged in head space *after* the resting head tilt (animate applies
    # head rotation = (0.07, 0.06, -0.12) + head_pose_offset about the head centre)
    head = bpy.data.objects["Human_Head"]
    po = tuple(sc.get("head_pose_offset", (0, 0, 0)))
    from mathutils import Euler
    rh = Euler((head.rotation_euler.x + 0.07 + po[0], head.rotation_euler.y + 0.06 + po[1],
                head.rotation_euler.z - 0.12 + po[2])).to_matrix().to_4x4()
    head_world = hroot.matrix_world @ head.matrix_local.to_translation()
    look = (MID_MASCOTS - head_world)
    local = (hroot.matrix_world.to_3x3() @ rh.to_3x3()).inverted() @ look
    g = Vector((local.x, 0, local.z)).normalized() * 0.035     # pupils clearly on Claude and Codex (reference)
    print("GAZE local", tuple(round(c, 3) for c in local), "g", tuple(round(c, 4) for c in g),
          "head", tuple(round(c, 3) for c in head_world))
    for v in bpy.data.objects["Human_Pupils"].data.vertices:
        v.co += g

    # 4. Codex on the coffee table, a little turned to the camera side
    gx = {"__name__": "codex", "__file__": os.path.join(HERE, "codex_mascot.py")}
    exec(compile(open(gx["__file__"]).read(), gx["__file__"], "exec"), gx)
    croot, _focus = gx["build_codex"](room, location=tuple(CODEX), rot_z=-15)  # turned a little toward her (reference)
    gx["add_codex_bloom"](sc, threshold=2.5)            # only the glowing glyph blooms in daylight (no halo on Claude)
    # bigger coffee table (reference): the mascots stand on a broad top right in front of her
    o = bpy.data.objects.get("CoffeeTable")
    tmat = o.data.materials[0]
    bpy.data.objects.remove(o, do_unlink=True)
    TW, TD, TCX, TCY, DZ, DY = 1.46, 0.62, TABLE_DX, -0.37, 0.0, -0.08   # a little higher and nearer the sofa: mascots at her eye line
    _mesh("CoffeeTable", [_box((TCX, TCY, 0.445 + DZ), (TW, TD, 0.045), bevel=0.008)]
          + [_box((TCX + sx * (TW / 2 - 0.06), TCY + sy * (TD / 2 - 0.06), (0.425 + DZ) / 2), (0.05, 0.05, 0.425 + DZ))
             for sx in (-1, 1) for sy in (-1, 1)], tmat, room)
    for n in ("Mug", "Mug_Handle", "Mug_Coffee", "Succulent_Pot", "Succulent", "Table_Book"):
        ob = bpy.data.objects.get(n)
        if ob:
            ob.location.z += DZ
            ob.location.y += DY             # table a little further out from the sofa (reference)
    o = bpy.data.objects.get("Rug")
    if o:
        o.location.x += TABLE_DX
    claude = bpy.data.objects["Mascot_Root"]
    claude.location, claude.rotation_euler = CLAUDE, (0, 0, 0)   # faces the camera, like the reference
    book = bpy.data.objects.get("Table_Book")
    if book:                                            # book slides back to make room for Codex
        for v in book.data.vertices:
            v.co += Vector((0.16 + TABLE_DX, 0.02, 0))
    rim = bpy.data.objects.get("Rim_MascotWarm")
    if rim:
        tgt = CLAUDE + Vector((0, 0, 0.1))
        rim.location = tgt + Vector((0.35, 0.35, 0.40))
        rim.rotation_euler = (tgt - rim.location).to_track_quat("-Z", "Y").to_euler()
        rim.data.energy *= 0.35                         # daylight: just a hint of rim, no hot edge

    # 5. Daylight
    for n in ("Key_SoftWarm", "Fill_RoomCool", "Rim_HairWarm"):
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    sd = bpy.data.lights.new("Sun_Morning", "SUN")
    sd.energy, sd.color, sd.angle = 2.2, (1.0, 0.86, 0.68), R(5.0)   # gentle, soft-edged morning sun
    sun = bpy.data.objects.new("Sun_Morning", sd)
    lights.objects.link(sun)
    sun.location = SUN_FROM
    sun.rotation_euler = (SUN_TO - SUN_FROM).to_track_quat("-Z", "Y").to_euler()
    try:                                                    # light linking: Maya never gets hard sun on face/hands
        excl = bpy.data.collections.new("Sun_NoMaya")
        for o in bpy.data.objects:
            if o.name.startswith(("Human_", "Hair")) or o.parent and o.parent.name.startswith("Human_"):
                excl.objects.link(o)
        sun.light_linking.receiver_collection = excl
        for item in excl.collection_objects:
            item.light_linking.link_state = "EXCLUDE"
        print("Sun light-linking: excluded", len(excl.objects), "Maya objects")
    except Exception as e:
        print("Sun light-linking unavailable:", e)
    # soft daylight bounce from the window side and the room, no hard shadows
    _area("Fill_Daylight", lights, (-1.2, -1.8, 1.9), (-0.2, 0.4, 0.6), hx("#F6EFE4"), 150, 2.5)
    _area("Fill_WindowSoft", lights, (-1.9, 0.0, 1.5), (-0.3, 0.3, 0.6), hx("#DDEBF7"), 60, 1.2)
    _area("Rim_HairMorning", lights, (-0.85, 1.05, 1.25), tuple(HEAD), hx("#FFE9CF"), 14, 0.6)
    _area("Fill_CodexFront", lights, tuple(CODEX + Vector((0.25, -0.55, 0.30))), tuple(CODEX + Vector((0, 0, 0.1))),
          hx("#F4F1FF"), 4, 0.4)
    world = sc.world
    if world and world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg:
            bg.inputs["Color"].default_value = (*hx("#BFD3E6"), 1)
            bg.inputs["Strength"].default_value = 0.35
    sc.view_settings.exposure = -0.9


apply_morning()
