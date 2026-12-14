"""
Codex desk mascot (low-poly), built to the user's spec (image_71qTjm.png), refined for image_yy-rpX.png and
image_yVGobI.png:

  * body   - 3 distinct Icosphere puffs (subdivisions=2, Y scale 0.72 x 1.25 = plump): left main puff, tall
             round top dome, forward-bulging right puff; boolean-unioned with the valleys between them kept
  * colour - Principled BSDF (roughness 0.78, specular 0.15) driven by a diagonal ShaderNodeTexGradient:
             #2673FF electric blue (upper-left/top) -> #5B34E5 violet-indigo -> #6C22D9 purple -> #3B1478 base
  * feet   - two squashed Icospheres (subdivisions=2, scale 0.15/0.18/0.09), matte #191847, roughness 0.85
  * face   - chunky ">_": rounded pill bars (thickness 0.07), Emission #FFFFFF strength 3.0; ">" two equal
             arms meeting at 75 deg, "_" the length of one arm on the same baseline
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
FEET_HEX, GLYPH_HEX = "#191847", "#FFFFFF"
Y_FLAT = 0.72 * 1.25                      # +25% front-to-back depth: plump, not flat from the side
PUFFS = (((-0.22, 0.00, 0.44), 0.42, (1.0, 1.0, 1.0)),     # left main puff
         ((-0.02, 0.02, 0.68), 0.40, (1.0, 1.0, 1.0)),     # tall round top dome, clearly above both sides
         ((0.26, -0.10, 0.46), 0.36, (1.0, 1.0, 1.0)))     # right puff, bulging forward (crease shadow)
FEET = ((-0.22, -0.05, 0.10), (0.22, -0.05, 0.10))
FOOT_SCALE = (0.15, 0.18, 0.09)
# The left puff reaches z = 0.02, inside the feet, which would bury them. The cloud is lifted so its underside
# sits at the feet's middle, the feet showing underneath like the picture. The ">_" moves with it.
BODY_LIFT = float(os.environ.get("CODEX_LIFT", 0.07))   # right puff (bottom 0.10) rests on its foot
BAR_T = 0.07                              # chunky pill bars (2x the first 0.035)
CHEV_ANG = 75.0 / 2                       # each arm 37.5 deg off horizontal -> 75 deg at the tip
CHEV_LEN = 0.19 * 0.75                    # ">" shrunk 25%: compact and upright
_cx, _base = -0.22, 0.37                  # ">" centred on x = -0.22; its bottom tip and the "_" share z = 0.37
_dx, _dz = CHEV_LEN * math.cos(R(CHEV_ANG)), CHEV_LEN * math.sin(R(CHEV_ANG))
_apex = (_cx + _dx / 2, _base + _dz)      # right-pointing tip; arms end at (apex.x - dx, apex.z +/- dz)
GLYPHS = (("Codex_Chevron", (_apex[0] - _dx / 2, _apex[1] + _dz / 2), CHEV_LEN, CHEV_ANG),    # top arm
          ("Codex_Chevron", (_apex[0] - _dx / 2, _apex[1] - _dz / 2), CHEV_LEN, -CHEV_ANG),   # bottom arm
          ("Codex_Cursor", (-0.02, _base), CHEV_LEN, 0.0))         # "_": one arm long, on the ">" baseline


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
    b.inputs["Roughness"].default_value = 0.78
    _spec(b, 0.15)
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
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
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


def _bar(bm_out, length, ang_deg, centre):
    """Rounded low-poly bar in the XZ plane, BAR_T thick, slightly deep in Y; rotated about Y then placed."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(length, BAR_T * 0.8, BAR_T), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=BAR_T * 0.45, segments=2,
                    affect="EDGES", profile=0.5, clamp_overlap=True)
    M = Matrix.Translation(centre) @ Matrix.Rotation(R(ang_deg), 4, "Y")
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    tmp = bpy.data.meshes.new("t"); bm.to_mesh(tmp); bm.free()
    bm_out.from_mesh(tmp); bpy.data.meshes.remove(tmp)


def build_codex(C, location=(0, 0, 0), rot_z=0.0):
    for o in [o for o in bpy.data.objects if o.name.startswith("Codex_")]:
        bpy.data.objects.remove(o, do_unlink=True)

    # 1. four-puff cloud, boolean union -> one solid, flat faceted mesh
    puffs = [_ico_obj(f"Codex_Puff{i}", C, Vector(c) + Vector((0, 0, BODY_LIFT)), r, (sx, Y_FLAT * sy, sz))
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
    depth = {}                                               # one depth per glyph so the ">" strokes meet
    for name, (x, z), length, ang in GLYPHS:
        z += BODY_LIFT
        ux, uz = math.cos(R(ang)), -math.sin(R(ang))         # bar direction after rotation about Y
        for i in range(13):                                  # front-most facet under the bar: never buried
            t = i / 12 - 0.5
            for w in (-BAR_T / 2, 0.0, BAR_T / 2):
                px, pz = x + ux * length * t - uz * w, z + uz * length * t + ux * w
                h = tree.ray_cast(Vector((px, -2.0, pz)), Vector((0, 1, 0)))[0]
                depth[name] = min(depth.get(name, 0.0), h.y if h else -0.34)
    meshes = {}
    for name, (x, z), length, ang in GLYPHS:
        meshes.setdefault(name, bmesh.new())
        if name == "Codex_Chevron":                          # run each stroke a bar-width past the apex so the
            e = BAR_T * 0.45                                 # rounded tips overlap into one clean point
            x, z, length = x + math.cos(R(ang)) * e / 2, z - math.sin(R(ang)) * e / 2, length + e
        _bar(meshes[name], length, ang, Vector((x, depth[name] + BAR_T * 0.1, z + BODY_LIFT)))
    objs = {}
    for name, bm in meshes.items():
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); _shade_flat(me)
        me.materials.append(glyph_m)
        ob = bpy.data.objects.new(name, me); C.objects.link(ob); ob.parent = body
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
    ld.color, ld.energy, ld.shadow_soft_size = (0.75, 0.82, 1.0), 0.1, 0.05
    lo = bpy.data.objects.new("Codex_FaceGlow", ld); C.objects.link(lo); lo.parent = body
    lo.location = (-0.1, -0.7, 0.47 + BODY_LIFT)
    top = max(v.co.z for v in body_me.vertices)
    focus = _empty("Codex_FocusTarget", C, bounce, loc=(0, -0.3, top * 0.5), size=0.1)
    print(f"Codex mascot: {len(body_me.polygons)} faces, design {width:.2f} x {top:.2f}, "
          f"scene {CODEX_WIDTH:.3f} x {top * k:.3f} m")
    return root, focus
