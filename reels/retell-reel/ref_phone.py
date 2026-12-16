"""The phone exactly like the one in the reference girl's hand: one plain low-poly slab with sharp,
barely-chamfered corners, matte dark plum (sampled from the reference: back ~sRGB 45,28,37 in shade,
107,83,96 lit), no camera bump, no gloss. Replaces the mesh of the in-hand "Phone" object (its transform,
animation, visibility keys and children stay). Her view of the phone (pov.py) uses the same case colour."""
import bmesh

CASE = (0.045, 0.028, 0.038)          # linear: matte dark plum-grey (reference)
SCREEN = (0.004, 0.004, 0.006)


def _mat(bpy, name, col, rough):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    for k in ("Specular IOR Level", "Specular"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.15
            break
    return m


def restyle(bpy, size):
    ob = bpy.data.objects.get("Phone")
    if ob is None:
        return
    W, T, H = size
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= W; v.co.y *= T; v.co.z *= H
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.0018, segments=1, affect="EDGES")   # tiny chamfer: low-poly edge catch
    for f in bm.faces:
        f.material_index = 1 if f.normal.y > 0.9 else 0      # +Y faces her: dark screen; everything else the case
    me = bpy.data.meshes.new("Phone_ref")
    bm.to_mesh(me); bm.free()
    me.materials.append(_mat(bpy, "M_RefPhoneCase", CASE, 0.9))
    me.materials.append(_mat(bpy, "M_RefPhoneScreen", SCREEN, 0.3))
    for p in me.polygons:
        p.use_smooth = False                                  # flat facets like the reference
    old = ob.data
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
