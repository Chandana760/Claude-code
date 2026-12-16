"""Plump star/cloud Claude (user request): one low-poly mesh in place of the boxy body + feet.
Central sphere + rounded top lobe + 2 upper-side lobes + 2 lower-side lobes + 2 stubby feet, ~1.1:1 width:height,
fused (voxel remesh), decimated to ~180 triangles, flat shaded, matte coral-orange #E86A33.
Swaps only the mesh data of Mascot_Body (same object: position, bounce and the eye keyframes are untouched)."""
import math

CORAL = (0.807, 0.141, 0.033, 1.0)        # #E86A33 in linear
FRONT_Y = -0.060                           # body front at the eye bars (eyes sit at y -0.063, z 0.091)
PARTS = [  # (centre x, z, radius, y-scale): eyes (z 0.091) sit just above mid-height, like the reference
    ((0.000, 0.088), 0.064, 0.92),         # central sphere
    ((0.000, 0.146), 0.044, 0.85),         # prominent top lobe
    ((-0.070, 0.120), 0.040, 0.85), ((0.070, 0.120), 0.040, 0.85),   # upper-side lobes
    ((-0.078, 0.056), 0.040, 0.85), ((0.078, 0.056), 0.040, 0.85),   # lower-side lobes
    ((-0.034, 0.020), 0.024, 0.90), ((0.034, 0.020), 0.024, 0.90),   # round stubby feet
]
TRIS = 180


def build(bpy):
    import bmesh
    body = bpy.data.objects["Mascot_Body"]
    bm = bmesh.new()
    for (x, z), r, sy in PARTS:
        m = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
        for v in m["verts"]:
            v.co.y *= sy
            v.co.x += x; v.co.z += z
    me = bpy.data.meshes.new("Mascot_Star"); bm.to_mesh(me); bm.free()
    tmp = bpy.data.objects.new("Mascot_StarTmp", me); bpy.context.scene.collection.objects.link(tmp)
    rm = tmp.modifiers.new("fuse", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = 0.006
    sm = tmp.modifiers.new("soft", "SMOOTH"); sm.iterations = 4; sm.factor = 0.6
    dec = tmp.modifiers.new("lowpoly", "DECIMATE"); dec.decimate_type = "COLLAPSE"
    tmp.modifiers.remove(dec)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update(); full = tmp.evaluated_get(dg).to_mesh(); nfull = sum(len(p.vertices) - 2 for p in full.polygons)
    tmp.evaluated_get(dg).to_mesh_clear()
    dec = tmp.modifiers.new("lowpoly", "DECIMATE"); dec.decimate_type = "COLLAPSE"; dec.ratio = TRIS / max(nfull, 1)
    dg.update()
    ev = tmp.evaluated_get(dg)
    new = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
    bpy.data.objects.remove(tmp, do_unlink=True); bpy.data.meshes.remove(me)
    bm = bmesh.new(); bm.from_mesh(new)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    ys = min(v.co.y for v in bm.verts)
    for v in bm.verts:                                      # front of the body right behind the eye bars
        v.co.y += FRONT_Y - ys
    for f in bm.faces: f.smooth = False                     # flat-shaded facets
    bm.to_mesh(new); bm.free()
    mat = bpy.data.materials["M_Claude_Body"]
    if mat.use_nodes:
        b = next((nd for nd in mat.node_tree.nodes if nd.type == "BSDF_PRINCIPLED"), None)
        if b:
            b.inputs["Base Color"].default_value = CORAL; b.inputs["Roughness"].default_value = 0.85
            for k in ("Specular IOR Level",):
                if k in b.inputs: b.inputs[k].default_value = 0.2
    mat.diffuse_color = CORAL
    new.materials.clear(); new.materials.append(mat)
    old = body.data; body.data = new; new.name = "Mascot_Body"
    if old.users == 0: bpy.data.meshes.remove(old)
    feet = bpy.data.objects.get("Mascot_Feet")              # feet are part of the star now
    if feet:
        if feet.animation_data: feet.animation_data_clear()
        feet.hide_render = feet.hide_viewport = True
    return len(new.polygons)


SKIN = (0.888, 0.479, 0.335, 1.0)          # #F2B89B in linear
HAND = [((-0.024, 0.012, -0.038), (0.028, 0.022, 0.036), (0, 20, 0)),    # mitten over the phone's lower-left edge
        ((-0.052, 0.004, -0.072), (0.030, 0.026, 0.040), (0, 40, 0))]    # palm/wrist down-left into her sleeve cuff


def phone_hand(bpy, blobs=None):
    """Plump rounded low-poly mitten (#F2B89B, flat) wrapping the phone's lower-left edge and running into her cuff;
    parented to the phone so it follows it and hides with it."""
    import bmesh
    from mathutils import Euler, Matrix
    phone = bpy.data.objects["Phone"]
    bm = bmesh.new()
    for c, r, e in (blobs or HAND):
        m = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        R = Euler([math.radians(a) for a in e]).to_matrix().to_4x4()
        T = Matrix.Translation(c) @ R @ Matrix.Diagonal((r[0], r[1], r[2], 1.0))
        bmesh.ops.transform(bm, matrix=T, verts=m["verts"])
    for f in bm.faces: f.smooth = False
    me = bpy.data.meshes.new("Phone_Mitten"); bm.to_mesh(me); bm.free()
    m = bpy.data.materials.new("M_PhoneMitten"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = SKIN; b.inputs["Roughness"].default_value = 0.8
    b.inputs["Emission Color"].default_value = SKIN; b.inputs["Emission Strength"].default_value = 0.25   # not a dark lump against the light
    me.materials.append(m)
    ob = bpy.data.objects.new("Phone_Mitten", me); bpy.context.scene.collection.objects.link(ob)
    ob.parent = phone
    ob.scale = [1 / s if s else 1 for s in phone.scale]
    d = ob.driver_add("hide_render").driver; d.type = "AVERAGE"
    var = d.variables.new(); var.targets[0].id = phone; var.targets[0].data_path = "hide_render"
    return ob
