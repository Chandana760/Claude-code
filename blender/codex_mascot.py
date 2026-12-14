"""
Codex desk mascot (low-poly), built to the user's spec (image_71qTjm.png), refined for image_yy-rpX.png,
image_yVGobI.png, image_-i_Pxq.png, image_Rp2_fH.png, image_lcfmLQ.png and image_4DTVLU.png; proportions re-measured from the reference video:

  * body   - 4 Icospheres (subdivisions=2) boolean-unioned into one watertight cloud: a wide base ellipsoid
             (one continuous flat underside), wide left puff, low round top dome and a forward upper-right
             purple puff; wider than tall, creases kept
  * colour - Principled BSDF (roughness 0.78, specular 0.15) driven by a diagonal ShaderNodeTexGradient:
             #2673FF electric blue (upper-left/top) -> #5B34E5 violet-indigo -> #6C22D9 purple -> #3B1478 base
  * feet   - two squashed Icospheres (subdivisions=2, scale 0.15/0.18/0.09), matte #191847, roughness 0.85
  * face   - capsule ">_": bars 0.046 thick with rounded 0.015 bevels, Emission #FFFFFF strength 3.0; ">"
             two 0.16 arms at +/-35 deg (70 deg point) centred at (-0.16, 0.46), "_" 0.13 long at x 0.03 on the
             ">" bottom-tip baseline,
             flush on the front (-Y) surface
  * every mesh flat shaded; feet + bars parented to the body; origin (0,0,0) at the bottom of the feet

Design units (body ~1.25 wide); build_codex() scales the whole thing to CODEX_WIDTH metres for the sets.

    exec(open("blender/codex_mascot.py").read())
    root, focus = build_codex(collection, location=(x, y, z), rot_z=10)

Rig (custom props on Codex_Root, like Mascot_Root):
    hop (0..1) -> 0..6 cm hop        tilt (-1..1) -> +/-15 deg side tilt     squash (-1..1) -> squash/stretch
    glow (0..2) -> ">_" brightness   cursor (0/1) -> "_" visible (blink)
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

R = math.radians
CODEX_WIDTH = float(os.environ.get("CODEX_WIDTH", 0.25))   # metres in the sets (Claude is 0.25)

# rich, saturated ramp: electric blue (upper-left/top) -> violet-indigo -> deep purple (right puff) -> base
RAMP = ((0.00, "#2673FF"), (0.42, "#5B34E5"), (0.72, "#6C22D9"), (1.00, "#3B1478"))
GRAD_ANGLE = -55.0                        # gradient axis: rightwards and (more) downwards
FEET_HEX, GLYPH_HEX = "#3B3172", "#FFFFFF"   # deep indigo, same family as the body (reference)
# Proportions measured from the Codex close-ups in the reference reel (ref.mp4 at 7.6 / 10.2 / 23.4 / 43.2 s),
# body 1.2 wide: nearly as tall as wide (body top 1.15, feet fully visible under it), a big round left lobe,
# a round top dome just right of centre, a small high right puff standing forward, a wide rounded bottom.
# Re-measured from the full-size reference frame (ref.mp4 @ 7.6 s): a wide belly with three puffs sitting on
# top of it - left puff (lower), round middle dome (highest), right puff - and a soft crease between them.
PUFFS = (((0.00, 0.00, 0.44), 1.00, (0.585, 0.36, 0.30)), # wide, full belly (one continuous rounded underside)
         ((-0.33, 0.00, 0.66), 0.26, (1.0, 0.92, 1.0)),    # left puff (blue)
         ((0.03, 0.00, 0.745), 0.30, (1.0, 0.85, 0.94)),   # middle dome, highest (rounder, not tall)
         ((0.35, -0.06, 0.64), 0.23, (1.0, 0.95, 1.0)))    # right puff (purple), a little forward
FEET = ((-0.27, -0.05, 0.10), (0.25, -0.05, 0.10))
FOOT_SCALE = (0.15, 0.18, 0.11)   # 0.22 tall: tops tuck into the belly, no gap
BODY_LIFT = float(os.environ.get("CODEX_LIFT", 0.0))   # full height, like the video (not squat)
BAR_T, BAR_BEVEL = 0.050, 0.004           # capsule strokes with cleanly rounded ends
BAR_DEPTH = 0.035                         # front-to-back depth of the bars (mostly sunk into the body)
CHEV_CENTRE, CHEV_HALF, CHEV_LEN = (-0.19, 0.535), 33.6, 0.20  # ">" a bit smaller, in from the left edge
CHEV_APEX = (CHEV_CENTRE[0] + CHEV_LEN * math.cos(R(CHEV_HALF)) / 2, CHEV_CENTRE[1])   # its right-hand tip
DASH_CENTRE, DASH_LEN = (0.085, 0.496), 0.17                   # "_" low by the ">", raised off the facet tip
GLOW_ENERGY = float(os.environ.get("CODEX_GLOW_W", 0.06))      # faint light the strokes throw on the body
TOP_SOFTEN = 0.0                          # (no peak to soften on this rounder dome)


def _lin(h):
    def c(v):
        v /= 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return tuple(c(int(h[i:i + 2], 16)) for i in (1, 3, 5))


def _new_mat(name):
    m = bpy.data.materials.get(name)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def _spec(b, v):
    for n in ("Specular IOR Level", "Specular"):
        if n in b.inputs:
            b.inputs[n].default_value = v
            return


def _grad_coord(co):
    a = R(GRAD_ANGLE)
    return co.x * math.cos(a) + co.z * math.sin(a)


def _body_mat(lo, hi):
    """Diagonal LINEAR gradient in object space: 0 at the upper-left, 1 at the lower-right base."""
    m, b = _new_mat("M_Codex_Body")
    nt = m.node_tree
    b.inputs["Roughness"].default_value = 0.82
    _spec(b, 0.05)                      # almost no white sheen: keeps the blue-violet deep and saturated
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, R(GRAD_ANGLE), 0)       # x' = x cos a + z sin a
    s = 1.0 / (hi - lo)
    mp.inputs["Scale"].default_value = (s, s, s)                     # scale first, then rotate, then offset
    mp.inputs["Location"].default_value = (-lo * s, 0, 0)
    gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "LINEAR"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = RAMP[0][0], (*_lin(RAMP[0][1]), 1)
    els[1].position, els[1].color = RAMP[-1][0], (*_lin(RAMP[-1][1]), 1)
    for pos, hexc in RAMP[1:-1]:
        els.new(pos).color = (*_lin(hexc), 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], gr.inputs["Vector"])
    nt.links.new(gr.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def _flat_mat(name, hexc, rough):
    m, b = _new_mat(name)
    b.inputs["Base Color"].default_value = (*_lin(hexc), 1)
    b.inputs["Roughness"].default_value = rough
    _spec(b, 0.05)
    return m


def _emit_mat(name, hexc, strength):
    m = bpy.data.materials.get(name)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*_lin(hexc), 1)
    em.inputs["Strength"].default_value = strength
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    # fade out only where the stroke is seen edge-on (at the body's silhouette in side views), so the glow
    # never looks like it sticks out of the mascot; face-on it is untouched
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    vt = nt.nodes.new("ShaderNodeVectorTransform")
    vt.vector_type, vt.convert_from, vt.convert_to = "VECTOR", "WORLD", "OBJECT"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")          # camera direction vs Codex's front (-Y): >55 deg off -> fade
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.40, -0.62
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Incoming"], vt.inputs["Vector"])
    nt.links.new(vt.outputs["Vector"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Y"], mr.inputs["Value"])
    lp = nt.nodes.new("ShaderNodeLightPath")         # fade only what the camera sees: the glyph still lights
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0   # the body
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], inv.inputs[1])
    nt.links.new(mr.outputs["Result"], mx.inputs[0]); nt.links.new(inv.outputs["Value"], mx.inputs[1])
    nt.links.new(mx.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])        # Fac 0 (seen from the side) -> invisible
    nt.links.new(em.outputs["Emission"], mix.inputs[2])    # Fac 1 (front / three-quarter) -> glow
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m, em


def _ico_obj(name, coll, loc, r, scale):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    ob.location, ob.scale = loc, scale
    return ob


def _shade_flat(me):
    for p in me.polygons:               # same result as bpy.ops.object.shade_flat(), no context needed
        p.use_smooth = False


def _empty(name, coll, parent=None, loc=(0, 0, 0), size=0.05, shape="PLAIN_AXES"):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type, e.empty_display_size = shape, size
    coll.objects.link(e)
    e.parent, e.location = parent, loc
    return e


def _drive(ob, path, idx, root, var, expr):
    fc = ob.driver_add(path, idx) if idx is not None else ob.driver_add(path)
    v = fc.driver.variables.new()
    v.name, v.type = var, "SINGLE_PROP"
    v.targets[0].id, v.targets[0].data_path = root, f'["{var}"]'
    fc.driver.expression = expr
    return fc


def _capsule(p0, p1, h, cap_segs=8):
    """Convex 2D outline (x, z) of a pill from p0 to p1 with radius h: clean round ends, no corners."""
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]
    base = math.atan2(dz, dx)
    pts = []
    for centre, start in ((p1, base - math.pi / 2), (p0, base + math.pi / 2)):
        for k in range(cap_segs + 1):
            t = start + math.pi * k / cap_segs
            pts.append((centre[0] + h * math.cos(t), centre[1] + h * math.sin(t)))
    return pts


def _glyph_outlines():
    """">" = two pill strokes meeting at the tip; "_" = one pill. Same thickness, clean round ends (video)."""
    h, a = BAR_T / 2, R(CHEV_HALF)
    ax, az = CHEV_APEX
    ca, sa = math.cos(a), math.sin(a)
    top, bot = (ax - CHEV_LEN * ca, az + CHEV_LEN * sa), (ax - CHEV_LEN * ca, az - CHEV_LEN * sa)
    dx, dz = DASH_CENTRE
    return {"Codex_Chevron": [_capsule(top, (ax, az), h), _capsule(bot, (ax, az), h)],
            "Codex_Cursor": [_capsule((dx - DASH_LEN / 2 + h, dz), (dx + DASH_LEN / 2 - h, dz), h)]}


def _fit_plane(polys, tree, body_verts, proud=0.008):
    """One flat plane for the whole ">_" (straight, crisp strokes like the video), tilted to the average body
    normal under the emblem and pushed forward until no body facet under (or near) a stroke pokes through."""
    xs = [x for poly in polys for x, _ in poly]; zs = [z for poly in polys for _, z in poly]
    x0, x1, z0, z1 = min(xs) - 0.03, max(xs) + 0.03, min(zs) - 0.03, max(zs) + 0.03
    pts, nrm = [], Vector((0, 0, 0))
    for i in range(25):
        for j in range(13):
            x, z = x0 + (x1 - x0) * i / 24, z0 + (z1 - z0) * j / 12
            hit, n = tree.ray_cast(Vector((x, -2.0, z)), Vector((0, 1, 0)))[:2]
            if hit:
                pts.append(hit); nrm += n
    n = nrm.normalized() if nrm.length else Vector((0, -1, 0))
    c = sum(pts, Vector((0, 0, 0))) / len(pts)
    front = [v for v in body_verts if x0 <= v.x <= x1 and z0 <= v.z <= z1 and v.y < c.y + 0.1]
    shift = max((p - c).dot(n) for p in pts + front) + proud   # every surface point / facet corner behind it
    return c + n * shift, n


def _prism(polys, origin, n):
    """Extrude convex 2D outlines, projected along Y onto the plane (origin, n), BAR_DEPTH back into the body."""
    bm = bmesh.new()

    def on_plane(x, z):
        return Vector((x, origin.y - (n.x * (x - origin.x) + n.z * (z - origin.z)) / n.y, z))

    for poly in polys:
        f = [on_plane(x, z) for x, z in poly]
        fv = [bm.verts.new(p) for p in f]
        bv = [bm.verts.new(p - n * BAR_DEPTH) for p in f]
        bm.faces.new(fv[::-1]); bm.faces.new(bv)
        for i in range(len(fv)):
            k = (i + 1) % len(fv)
            bm.faces.new((fv[i], fv[k], bv[k], bv[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def _conform_prism(polys, tree, proud=0.002, reach=0.03):
    """Extrude each convex 2D outline as a thin bar that follows the body's front surface (like the video's
    painted-on glow): the front face is a fine ring mesh, every vertex pushed onto the front-most body point
    within `reach` (a smooth envelope over the facets, so no kinks and never buried), then `proud` forward."""
    bm = bmesh.new()
    ring_r = [(dx * reach, dz * reach) for dx, dz in [(0, 0)] +
              [(math.cos(a), math.sin(a)) for a in (i * math.pi / 4 for i in range(8))] +
              [(0.5 * math.cos(a), 0.5 * math.sin(a)) for a in (i * math.pi / 4 for i in range(8))]]

    def front_y(x, z):
        ys = [h[0].y for dx, dz in ring_r
              for h in (tree.ray_cast(Vector((x + dx, -2.0, z + dz)), Vector((0, 1, 0))),) if h[0] is not None]
        return min(ys) - proud if ys else None

    # one smooth quadratic surface y(x, z) fitted to the body front under the whole ">_", then moved forward
    # until it is in front of every facet: gently curved with the body, no kinks over facet ridges
    import numpy as np
    xs = [x for poly in polys for x, _ in poly]; zs = [z for poly in polys for _, z in poly]
    gx = np.linspace(min(xs) - 0.02, max(xs) + 0.02, 24); gz = np.linspace(min(zs) - 0.02, max(zs) + 0.02, 12)
    S = [(x, z, front_y(x, z)) for x in gx for z in gz]
    S = [t for t in S if t[2] is not None]
    A = np.array([[1, x, z, x * x, z * z, x * z] for x, z, _ in S]); Y = np.array([y for _, _, y in S])
    coef = np.linalg.lstsq(A, Y, rcond=None)[0]
    surf = lambda x, z: float(coef @ np.array([1, x, z, x * x, z * z, x * z]))
    lift = max(surf(x, z) - y for x, z, y in S)
    front_y = lambda x, z: surf(x, z) - lift

    for poly in polys:
        n = len(poly)
        cx, cz = sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n
        rings = []
        for t in (0.0, 0.25, 0.5, 0.75, 1.0):
            pts = [(cx, cz)] if t == 0 else [(cx + (x - cx) * t, cz + (z - cz) * t) for x, z in poly]
            rings.append([Vector((x, 0.0, z)) for x, z in pts])
        ys = {}
        for r in rings:
            for v in r:
                ys[(round(v.x, 6), round(v.z, 6))] = front_y(v.x, v.z)
        fallback = min(y for y in ys.values() if y is not None)
        F = [[bm.verts.new(Vector((v.x, ys[(round(v.x, 6), round(v.z, 6))] or fallback, v.z))) for v in r] for r in rings]
        c = F[0][0]
        for i in range(n):
            bm.faces.new((c, F[1][(i + 1) % n], F[1][i]))
        for k in range(1, len(F) - 1):
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new((F[k][i], F[k][j], F[k + 1][j], F[k + 1][i]))
        outer = F[-1]
        back = [bm.verts.new(v.co + Vector((0, BAR_DEPTH, 0))) for v in outer]
        bm.faces.new(back)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((outer[j], outer[i], back[i], back[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def build_codex(C, location=(0, 0, 0), rot_z=0.0):
    for o in [o for o in bpy.data.objects if o.name.startswith("Codex_")]:
        bpy.data.objects.remove(o, do_unlink=True)

    # 1. four-puff cloud, boolean union -> one solid, flat faceted mesh
    puffs = [_ico_obj(f"Codex_Puff{i}", C, Vector(c) + Vector((0, 0, BODY_LIFT)), r, (sx, sy, sz))
             for i, (c, r, (sx, sy, sz)) in enumerate(PUFFS)]
    base = puffs[0]
    for other in puffs[1:]:
        mod = base.modifiers.new(f"Union_{other.name}", "BOOLEAN")
        mod.operation, mod.object = "UNION", other
        if hasattr(mod, "solver"):
            mod.solver = "EXACT"
    bpy.context.view_layer.update()
    body_me = bpy.data.meshes.new_from_object(base.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    body_me.transform(base.matrix_world)            # bake location/scale: body origin = (0,0,0)
    peak = max(body_me.vertices, key=lambda v: v.co.z)
    peak.co.z -= TOP_SOFTEN                         # soft rounded dome instead of a pyramid tip
    for p in puffs:
        me = p.data; bpy.data.objects.remove(p, do_unlink=True); bpy.data.meshes.remove(me)
    body_me.name = "Codex_Body"
    _shade_flat(body_me)
    body_me.materials.clear()                       # the boolean leaves an empty slot behind
    d = [_grad_coord(v.co) for v in body_me.vertices]
    body_me.materials.append(_body_mat(min(d), max(d)))

    # rig: Root (placement + design->metres scale) > Bounce (hop/tilt) > Body (squash)
    xs = [v.co.x for v in body_me.vertices]
    width = max(xs) - min(xs)
    k = CODEX_WIDTH / width
    root = _empty("Codex_Root", C, loc=location, size=0.09, shape="CIRCLE")
    root.rotation_euler = (0, 0, R(rot_z))
    root.scale = (k, k, k)
    for prop, lo, hi in (("hop", 0, 1), ("tilt", -1, 1), ("squash", -1, 1), ("glow", 0, 2), ("cursor", 0, 1)):
        root[prop] = 1.0 if prop in ("glow", "cursor") else 0.0
        try:
            root.id_properties_ui(prop).update(min=lo, max=hi)
        except Exception:
            pass
    bounce = _empty("Codex_Bounce", C, root, size=0.5)
    _drive(bounce, "location", 2, root, "hop", f"hop * {0.06 / k:.5f}")
    _drive(bounce, "rotation_euler", 1, root, "tilt", "tilt * 0.2618")
    body = bpy.data.objects.new("Codex_Body", body_me); C.objects.link(body); body.parent = bounce
    for i in range(3):
        _drive(body, "scale", i, root, "squash", "1 - 0.25 * squash" if i == 2 else "1 / sqrt(1 - 0.25 * squash)")

    # 2. two stubby feet, bottoms at z = 0 (the spec's z 0.10 - 0.09 = 0.01, dropped 1 cm onto the desk)
    fm = bpy.data.meshes.new("Codex_Feet"); bm = bmesh.new()
    for (x, y, z) in FEET:
        ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        bmesh.ops.transform(bm, matrix=Matrix.Translation((x, y, FOOT_SCALE[2])) @ Matrix.Diagonal((*FOOT_SCALE, 1)),
                            verts=ret["verts"])
    bm.to_mesh(fm); bm.free(); _shade_flat(fm)
    fm.materials.append(_flat_mat("M_Codex_Feet", FEET_HEX, 0.85))
    feet = bpy.data.objects.new("Codex_Feet", fm); C.objects.link(feet); feet.parent = body

    # 3. ">_" from three rounded bars, each pushed onto the front surface (ray cast from the camera side)
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([v.co.copy() for v in body_me.vertices], [tuple(p.vertices) for p in body_me.polygons])
    glyph_m, em = _emit_mat("M_Codex_Glyph", GLYPH_HEX, 3.0)
    meshes = {}
    outl = {k: [[(x, z + BODY_LIFT) for x, z in poly] for poly in v] for k, v in _glyph_outlines().items()}
    for name, polys in outl.items():
        meshes[name] = _conform_prism(polys, tree)           # pill strokes that hug the body's curve
    objs = {}
    for name, bm in meshes.items():
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); _shade_flat(me)
        me.materials.append(glyph_m)
        ob = bpy.data.objects.new(name, me); C.objects.link(ob); ob.parent = body
        bv = ob.modifiers.new("SoftEdges", "BEVEL")          # hair-thin soft front edge, no groove/rim
        bv.width, bv.segments, bv.limit_method, bv.angle_limit = BAR_BEVEL, 2, "ANGLE", R(60)
        bv.harden_normals = False
        if hasattr(ob, "visible_shadow"):
            ob.visible_shadow = False
        objs[name] = ob
    fc = em.inputs["Strength"].driver_add("default_value")
    v = fc.driver.variables.new(); v.name, v.type = "glow", "SINGLE_PROP"
    v.targets[0].id, v.targets[0].data_path = root, '["glow"]'
    fc.driver.expression = "3.0 * glow"
    for path in ("hide_render", "hide_viewport"):
        _drive(objs["Codex_Cursor"], path, None, root, "cursor", "cursor < 0.5")

    # soft glow on whatever is in front of the face + camera focus target
    ld = bpy.data.lights.get("Codex_FaceGlow") or bpy.data.lights.new("Codex_FaceGlow", "POINT")
    ld.color, ld.energy, ld.shadow_soft_size = (0.85, 0.9, 1.0), GLOW_ENERGY, 0.01
    lo = bpy.data.objects.new("Codex_FaceGlow", ld); C.objects.link(lo); lo.parent = body
    lo.location = (-0.12, -0.60, 0.49 + BODY_LIFT)            # just in front of ">_": a soft halo on the body
    if hasattr(lo, "visible_glossy"):
        lo.visible_glossy = False                          # halo only, no hot specular dot
    _drive(ld, "energy", None, root, "glow", f"{GLOW_ENERGY} * glow")
    top = max(v.co.z for v in body_me.vertices)
    focus = _empty("Codex_FocusTarget", C, bounce, loc=(0, -0.3, top * 0.5), size=0.1)
    print(f"Codex mascot: {len(body_me.polygons)} faces, design {width:.2f} x {top:.2f}, "
          f"scene {CODEX_WIDTH:.3f} x {top * k:.3f} m")
    return root, focus


def add_codex_bloom(scene, threshold=0.8, strength=1.6, size=0.7):
    """Soft bloom on the glowing ">_" (Cycles has no bloom): compositor Fog Glow on pixels brighter than
    `threshold`, which in these sets is only emissive glyphs/screens. Blender 5 compositor node group;
    safe to call more than once."""
    ng = scene.compositing_node_group
    if ng is None:
        ng = bpy.data.node_groups.new("Compositing", "CompositorNodeTree")
        scene.compositing_node_group = ng
    if not any(it.in_out == "OUTPUT" for it in ng.interface.items_tree if getattr(it, "in_out", None)):
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    nodes = ng.nodes
    rl = next((n for n in nodes if n.type == "R_LAYERS"), None) or nodes.new("CompositorNodeRLayers")
    out = next((n for n in nodes if n.type == "GROUP_OUTPUT"), None) or nodes.new("NodeGroupOutput")
    g = nodes.get("Codex_Bloom") or nodes.new("CompositorNodeGlare")
    g.name = "Codex_Bloom"
    for sock, vals in (("Type", ("Fog Glow", "FOG_GLOW")), ("Quality", ("High", "HIGH")),
                       ("Threshold", (threshold,)), ("Strength", (strength,)), ("Size", (size,))):
        for v in vals:
            try:
                g.inputs[sock].default_value = v
                break
            except Exception:
                continue
    dst = out.inputs[0]
    src = dst.links[0].from_socket if dst.is_linked else rl.outputs["Image"]
    if src.node is not g:
        ng.links.new(src, g.inputs["Image"])
        ng.links.new(g.outputs[0], dst)
    return g
