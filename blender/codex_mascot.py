"""
Codex mascot: a low-poly cloud blob (blue -> violet gradient) with a glowing ">_" terminal face and two
round navy feet. Same build style as the Claude mascot in desk_characters.py (fused primitives, voxel
remesh, ~300 flat facets), so the two read as one cast. Reusable in any reel:

    exec(open("blender/codex_mascot.py").read())        # or importlib
    root, focus = build_codex(collection, location=(x, y, z), rot_z=10)

Rig (custom props on Codex_Root, like Mascot_Root):
    hop (0..1)      -> 0..6 cm hop          tilt (-1..1) -> +/-15 deg side tilt
    squash (-1..1)  -> squash/stretch about the feet
    glow (0..2)     -> face brightness (talk pulses)      cursor (0/1) -> "_" cursor visible (blink)
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

R = math.radians
CODEX_WIDTH = float(os.environ.get("CODEX_WIDTH", 0.25))     # metres, body width (Claude is 0.25)
CODEX_FACES = int(os.environ.get("CODEX_FACES", 240))
CODEX_BLUE, CODEX_VIOLET, CODEX_FEET = "#3557FF", "#9A48FF", "#1E1C8C"
CODEX_GLYPH = "#EAF1FF"


def _lin(h):
    def c(v):
        v /= 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return tuple(c(int(h[i:i + 2], 16)) for i in (1, 3, 5))


def _bsdf(m):
    m.use_nodes = True
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def _codex_body_mat():
    m = bpy.data.materials.get("M_Codex_Body") or bpy.data.materials.new("M_Codex_Body")
    b = _bsdf(m)
    nt = m.node_tree
    for n in [n for n in nt.nodes if n.type in ("ATTRIBUTE", "VALTORGB")]:
        nt.nodes.remove(n)
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "codex_grad"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*_lin(CODEX_BLUE), 1)
    ramp.color_ramp.elements[1].color = (*_lin(CODEX_VIOLET), 1)
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.25, 0.85
    nt.links.new(at.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.5
    for n in ("Specular IOR Level", "Specular"):
        if n in b.inputs:
            b.inputs[n].default_value = 0.35
            break
    return m


def _flat_mat(name, hexc, rough=0.7, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    b = _bsdf(m)
    b.inputs["Base Color"].default_value = (*_lin(hexc), 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        for n in ("Emission Color", "Emission"):
            if n in b.inputs:
                b.inputs[n].default_value = (*_lin(hexc), 1)
                break
        b.inputs["Emission Strength"].default_value = emit
    return m


def _ico(bm, loc, r, scale=(1, 1, 1), sub=3):
    ret = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    M = Matrix.Translation(loc) @ Matrix.Diagonal((*scale, 1))
    bmesh.ops.transform(bm, matrix=M, verts=ret["verts"])


def _rbox(bm, loc, size, bevel, seg=3):
    """beveled box, like the Claude mascot's building blocks"""
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    bmesh.ops.scale(tmp, vec=Vector(size), verts=tmp.verts)
    bmesh.ops.bevel(tmp, geom=tmp.edges[:] + tmp.verts[:], offset=bevel, segments=seg, affect="EDGES", profile=0.5)
    bmesh.ops.translate(tmp, vec=Vector(loc), verts=tmp.verts)
    m = bpy.data.meshes.new("t"); tmp.to_mesh(m); tmp.free(); bm.from_mesh(m); bpy.data.meshes.remove(m)


def _eval(ob):
    bpy.context.view_layer.update()
    return bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))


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


def build_codex(C, location=(0, 0, 0), rot_z=0.0):
    for o in [o for o in bpy.data.objects if o.name.startswith("Codex_")]:
        bpy.data.objects.remove(o, do_unlink=True)

    # 1. built exactly like the Claude mascot (beveled blocks fused by a voxel remesh, ~240 crisp facets),
    #    but cloud-shaped: a wide chunky body with three rounded bumps on top and soft side bumps
    me = bpy.data.meshes.new("Codex_Parts"); bm = bmesh.new()
    _rbox(bm, (0, 0, 0.50), (1.20, 0.68, 0.62), 0.24, 4)          # wide chunky body
    _rbox(bm, (-0.33, 0, 0.84), (0.48, 0.60, 0.44), 0.19, 3)      # top-left bump
    _rbox(bm, (0.04, 0, 0.92), (0.52, 0.60, 0.50), 0.21, 3)       # top-centre bump (tallest)
    _rbox(bm, (0.39, 0, 0.82), (0.46, 0.60, 0.42), 0.18, 3)       # top-right bump
    for x in (-0.58, 0.58):                                        # side bumps
        _rbox(bm, (x, 0, 0.52), (0.32, 0.56, 0.36), 0.13, 3)
    bm.to_mesh(me); bm.free()
    tmp = bpy.data.objects.new("Codex_FuseTmp", me); C.objects.link(tmp)
    rm = tmp.modifiers.new("Fuse", "REMESH"); rm.mode, rm.voxel_size = "VOXEL", 0.035
    sm = tmp.modifiers.new("Soften", "SMOOTH"); sm.factor, sm.iterations = 0.5, 2
    fused = _eval(tmp)
    for m_ in list(tmp.modifiers):
        tmp.modifiers.remove(m_)
    tmp.data = fused; bpy.data.meshes.remove(me)
    dc = tmp.modifiers.new("Facets", "DECIMATE"); dc.decimate_type = "COLLAPSE"
    tris = sum(len(p.vertices) - 2 for p in fused.polygons)
    dc.ratio = CODEX_FACES / tris
    for _ in range(3):
        body_me = _eval(tmp)
        n = len(body_me.polygons)
        if abs(n - CODEX_FACES) <= 20:
            break
        dc.ratio *= CODEX_FACES / max(n, 1); bpy.data.meshes.remove(body_me)
    bpy.data.objects.remove(tmp, do_unlink=True); bpy.data.meshes.remove(fused)

    foot_z, foot_r = 0.11, 0.1125
    foot_bottom = foot_z - foot_r * 0.8
    xs = [v.co.x for v in body_me.vertices]
    k = CODEX_WIDTH / (max(xs) - min(xs))
    to_world = Matrix.Diagonal((k, k, k, 1.0)) @ Matrix.Translation((0, 0, -foot_bottom))
    body_me.transform(to_world)

    # blue (lower-left) -> violet (upper-right) gradient, per face so the facets stay crisp
    zs = [v.co.z for v in body_me.vertices]; xs = [v.co.x for v in body_me.vertices]
    z0, z1, x0, x1 = min(zs), max(zs), min(xs), max(xs)
    att = body_me.attributes.new("codex_grad", "FLOAT", "FACE")
    for p in body_me.polygons:
        c = p.center
        att.data[p.index].value = 0.35 * (c.z - z0) / (z1 - z0) + 0.65 * (c.x - x0) / (x1 - x0)
    for p in body_me.polygons:
        p.use_smooth = False
    body_me.materials.append(_codex_body_mat())

    root = _empty("Codex_Root", C, loc=location, size=0.09, shape="CIRCLE")
    root.rotation_euler = (0, 0, R(rot_z))
    for prop, lo, hi in (("hop", 0, 1), ("tilt", -1, 1), ("squash", -1, 1), ("glow", 0, 2), ("cursor", 0, 1)):
        root[prop] = 1.0 if prop in ("glow", "cursor") else 0.0
        try:
            root.id_properties_ui(prop).update(min=lo, max=hi)
        except Exception:
            pass
    bounce = _empty("Codex_Bounce", C, root, size=0.05)
    _drive(bounce, "location", 2, root, "hop", "hop * 0.06")
    _drive(bounce, "rotation_euler", 1, root, "tilt", "tilt * 0.2618")
    body = bpy.data.objects.new("Codex_Body", body_me); C.objects.link(body); body.parent = bounce
    for i in range(3):
        _drive(body, "scale", i, root, "squash", "1 - 0.25 * squash" if i == 2 else "1 / sqrt(1 - 0.25 * squash)")

    # 2. two round navy feet
    fm = bpy.data.meshes.new("Codex_Feet"); bm = bmesh.new()
    for x in (-0.28, 0.28):                                        # stubby beveled cube feet, like Claude's
        _rbox(bm, (x, -0.04, foot_z), (0.28, 0.38, 0.18), 0.06, 2)
    bm.to_mesh(fm); bm.free(); fm.transform(to_world)
    for p in fm.polygons:
        p.use_smooth = False
    fm.materials.append(_flat_mat("M_Codex_Feet", CODEX_FEET, 0.6))
    feet = bpy.data.objects.new("Codex_Feet", fm); C.objects.link(feet); feet.parent = body

    # 3. glowing ">_" face, wrapped onto the front facets
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([v.co.copy() for v in body_me.vertices], [tuple(p.vertices) for p in body_me.polygons])
    s = k                                   # design -> world
    fz = 0.62                               # face centre height (design)
    th = 0.11 * s                          # stroke thickness
    strokes = []                            # (centre x, centre z, length, angle deg) in world units
    ax, cz, L = -0.05 * s, (fz - foot_bottom) * s, 0.30 * s     # ">" apex (right point), stroke length
    c35, s35 = math.cos(R(38)), math.sin(R(38))
    for sgn in (1, -1):                     # ">" chevron: two round-capped strokes meeting at the apex
        strokes.append(("chev", ax - c35 * L / 2, cz + sgn * s35 * L / 2, L, -38 * sgn))
    strokes.append(("cursor", 0.30 * s, cz - s35 * L, 0.22 * s, 0))
    glyph_m = _flat_mat("M_Codex_Glyph", CODEX_GLYPH, 0.4, emit=3.0)
    parts = {}
    for kind, x, z, length, ang in strokes:
        bm = bmesh.new()
        a = R(ang)
        ux, uz = math.cos(a), math.sin(a)
        vx, vz = -uz, ux
        hr = th / 2
        n = 20
        grid = []
        for i in range(n + 1):              # strip along the stroke, tapering into round caps
            tt = -length / 2 - hr + (length + 2 * hr) * i / n
            d = max(0.0, abs(tt) - length / 2)
            w = hr * math.sqrt(max(0.0, 1 - (d / hr) ** 2))
            w = max(w, hr * 0.12)
            row = []
            for j in (-1, 1):
                px = x + ux * tt + vx * j * w
                pz = z + uz * tt + vz * j * w
                hit = tree.ray_cast(Vector((px, -1.0, pz)), Vector((0, 1, 0)))[0]
                y = (hit.y if hit else -0.3 * s) - 0.0025
                row.append(bm.verts.new((px, y, pz)))
            grid.append(row)
        for i in range(n):
            bm.faces.new((grid[i][0], grid[i + 1][0], grid[i + 1][1], grid[i][1]))
        bm.normal_update()
        ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
        bmesh.ops.translate(bm, vec=Vector((0, 0.006, 0)), verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
        parts.setdefault(kind, []).append(bm)
    glyph_objs = {}
    for kind, bms in parts.items():
        gm = bpy.data.meshes.new(f"Codex_{kind}")
        out = bmesh.new()
        for b in bms:
            tmpm = bpy.data.meshes.new("t"); b.to_mesh(tmpm); out.from_mesh(tmpm); bpy.data.meshes.remove(tmpm); b.free()
        bmesh.ops.recalc_face_normals(out, faces=out.faces[:])
        out.to_mesh(gm); out.free()
        gm.materials.append(glyph_m)
        go = bpy.data.objects.new(f"Codex_{'Chevron' if kind == 'chev' else 'Cursor'}", gm)
        C.objects.link(go); go.parent = body
        if hasattr(go, "visible_shadow"):
            go.visible_shadow = False
        glyph_objs[kind] = go
    # glow + cursor blink drivers
    em = glyph_m.node_tree.nodes.get("Principled BSDF") or _bsdf(glyph_m)
    fc = em.inputs["Emission Strength"].driver_add("default_value")
    v = fc.driver.variables.new(); v.name, v.type = "glow", "SINGLE_PROP"
    v.targets[0].id, v.targets[0].data_path = root, '["glow"]'
    fc.driver.expression = "3.0 * glow"
    cur = glyph_objs["cursor"]
    for path in ("hide_render", "hide_viewport"):
        _drive(cur, path, None, root, "cursor", "cursor < 0.5")
    # soft blue glow light on whatever is in front of the face
    ld = bpy.data.lights.get("Codex_FaceGlow") or bpy.data.lights.new("Codex_FaceGlow", "POINT")
    ld.color, ld.energy, ld.shadow_soft_size = (0.65, 0.75, 1.0), 0.15, 0.05
    lo = bpy.data.objects.new("Codex_FaceGlow", ld); C.objects.link(lo); lo.parent = body
    lo.location = (0, -0.15, cz)
    top = max(v.co.z for v in body_me.vertices)
    focus = _empty("Codex_FocusTarget", C, bounce, loc=(0, -0.09, top * 0.5), size=0.03)
    print(f"Codex mascot: {len(body_me.polygons)} faces, width {CODEX_WIDTH} m, height {top:.3f} m")
    return root, focus
