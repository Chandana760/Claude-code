"""Her view of the phone (reference shots 3 and 9): a close phone prop held in her hand in front of the
over-the-shoulder camera, tilted, thumb on the screen, fist + sleeve at the bottom, in a dark brown case.
Visible only in those shots; her own body / phone hide there. Placement is in the camera's local space."""
import math
import bmesh
from mathutils import Matrix, Vector, Euler

# phone pose relative to the POV camera (-Z forward, +Y up)
DIST = 0.44                 # metres in front of the lens
SHIFT = (-0.022, 0.012)    # x (right), y (up) at that distance
TILT = 24                   # top of the phone tipped away from her (deg)
YAW = 16                    # screen turned a touch to the right: its left edge shows (deg)
ROLL = -8                   # top leans to the right in frame (deg)
SCREEN_BOOST = 2.4          # screen brighter in her view (reference: glowing white)
CASE_COLOR = (0.045, 0.020, 0.016)   # dark brown case (reference)
CASE_RIM, CASE_BACK = 0.007, -0.006  # bezel width around the screen, case pushed behind the glass
# hand pieces in PHONE-local space (-x = right in frame, +y = screen side toward her, z up); phone ~0.137 x 0.235 m
FIST = ((-0.050, -0.006, -0.140), (0.058, 0.046, 0.050), (0, 25, 0))
THUMB = ((-0.018, 0.022, -0.086), (0.017, 0.013, 0.036), (0, -25, 0))
SLEEVE = ((-0.060, 0.010, -0.160), (-0.060, 0.300, -0.320), 0.072)   # from the wrist along dir, radius


def _ellipsoid(bm, centre, radii, rot_deg, mat_index, subdiv=2):
    out = bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    m = Matrix.Translation(Vector(centre)) @ Euler([math.radians(a) for a in rot_deg]).to_matrix().to_4x4() \
        @ Matrix.Diagonal((*radii, 1.0))
    bmesh.ops.transform(bm, matrix=m, verts=out["verts"])
    for f in {f for v in out["verts"] for f in v.link_faces}:
        f.material_index = mat_index


def _sleeve(bm, start, direction, radius, mat_index):
    d = Vector(direction); L = d.length
    out = bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=radius, radius2=radius * 1.25, depth=L)
    q = d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(start) + d * 0.5) @ q, verts=out["verts"])
    for f in {f for v in out["verts"] for f in v.link_faces}:
        f.material_index = mat_index


def _case(bm, W, T, H, mat_index):
    out = bmesh.ops.create_cube(bm, size=1.0)
    vs = out["verts"]
    bmesh.ops.transform(bm, matrix=Matrix.Translation((0, CASE_BACK, 0))
                        @ Matrix.Diagonal((W + 2 * CASE_RIM, T, H + 2 * CASE_RIM, 1)), verts=vs)
    vset = set(vs)
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.verts[0] in vset and e.verts[1] in vset],
                    offset=0.010, segments=3, affect="EDGES")
    return vset


def phone_matrix(cam):
    cm = cam.matrix_world.normalized()
    local = Matrix.Translation((SHIFT[0], SHIFT[1], -DIST)) @ Matrix.Rotation(math.radians(ROLL), 4, "Z") \
        @ Matrix.Rotation(math.radians(-TILT), 4, "X") @ Matrix.Rotation(math.radians(YAW), 4, "Y") \
        @ Matrix.Rotation(math.radians(180), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")  # screen -> lens, up -> up
    return cm @ local


def build(bpy, cam_name="Cam_PhoneOTS"):
    cam = bpy.data.objects[cam_name]
    src = bpy.data.objects["Phone"]
    ph = bpy.data.objects.new("POV_Phone", src.data.copy())
    bpy.context.scene.collection.objects.link(ph)
    for i, m in enumerate(ph.data.materials):
        if m is None:
            continue
        if m.name.startswith("M_RetellPhone"):              # same live screen images, brighter
            c = m.copy()
            for n in c.node_tree.nodes:
                if n.type == "EMISSION":
                    n.inputs["Strength"].default_value *= SCREEN_BOOST
                elif n.type == "BSDF_PRINCIPLED":
                    n.inputs["Emission Strength"].default_value *= SCREEN_BOOST
            ph.data.materials[i] = c
    ph.matrix_world = phone_matrix(cam)
    co = [v.co for v in src.data.vertices]
    W, T, H = (max(c[k] for c in co) - min(c[k] for c in co) for k in range(3))
    skin = bpy.data.objects["Human_Hands"].data.materials[0]
    outfit = bpy.data.objects["Human_Body"].data.materials[0]
    case = bpy.data.materials.new("M_POVCase"); case.use_nodes = True
    b = case.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*CASE_COLOR, 1); b.inputs["Roughness"].default_value = 0.55
    cme = bpy.data.meshes.new("POV_Case"); cme.materials.append(case)
    cb = bmesh.new(); _case(cb, W, T, H, 0); cb.to_mesh(cme); cb.free()
    for p in cme.polygons:
        p.use_smooth = False
    cob = bpy.data.objects.new("POV_Case", cme); bpy.context.scene.collection.objects.link(cob)
    cob.parent = ph; cob.matrix_parent_inverse = Matrix.Identity(4)
    me = bpy.data.meshes.new("POV_Hand")
    for m in (skin, outfit):
        me.materials.append(m)
    bm = bmesh.new()
    _ellipsoid(bm, *FIST, 0)
    _ellipsoid(bm, *THUMB, 0)
    _sleeve(bm, SLEEVE[0], SLEEVE[1], SLEEVE[2], 1)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = False
    hand = bpy.data.objects.new("POV_Hand", me)
    bpy.context.scene.collection.objects.link(hand)
    hand.parent = ph; hand.matrix_parent_inverse = Matrix.Identity(4)
    ld = bpy.data.lights.new("POV_Glow", "POINT"); ld.energy = 6.0; ld.color = (1.0, 0.85, 0.7); ld.shadow_soft_size = 0.05
    gl = bpy.data.objects.new("POV_Glow", ld); bpy.context.scene.collection.objects.link(gl)
    gl.parent = ph; gl.location = (0.0, 0.09, -0.02)    # screen light onto her thumb (reference)
    return [ph, hand, gl, cob]


HIDE_IN_POV = ["Human_Body", "Human_Hands", "Human_Torso", "Human_Outfit_TeeCollar", "Human_Chair", "Phone", "PhoneGlow"]


def _drop_hide_keys(o):
    a = o.animation_data.action if o.animation_data else None
    if a is None:
        return
    for layer in getattr(a, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                for fc in [f for f in cb.fcurves if f.data_path == "hide_render"]:
                    cb.fcurves.remove(fc)


def keyframe(bpy, pov_obs, pov_cams=("Cam_PhoneOTS", "Cam_CallOTS"), also_hide=("Cam_ScreenCU", "Cam_ScreenCU2")):
    """POV rig visible only while a POV camera is live; her body + real phone hidden then."""
    sc = bpy.context.scene
    marks = sorted((m.frame, m.camera.name if m.camera else "") for m in sc.timeline_markers)
    for nm in HIDE_IN_POV:
        o = bpy.data.objects.get(nm)
        if o is None:
            continue
        was = {}
        for f, _ in marks:                         # what the build already decided at each cut
            sc.frame_set(f); was[f] = o.hide_render
        _drop_hide_keys(o)
        for f, c in marks:
            o.hide_render = True if (c in pov_cams or c in also_hide) else was[f]
            o.keyframe_insert("hide_render", frame=f)
    for o in pov_obs:
        for f, c in marks:
            o.hide_render = c not in pov_cams
            o.keyframe_insert("hide_render", frame=f)


SCREEN_CAMS = ("Cam_ScreenCU", "Cam_ScreenCU2")


def _at_marks(bpy, ob, path, cams, on_value, frames_marks):
    """key a property per cut: on_value while one of cams is live, the object's own value otherwise"""
    base = getattr(ob, path).copy() if hasattr(getattr(ob, path), "copy") else getattr(ob, path)
    for f, c in frames_marks:
        setattr(ob, path, on_value if c in cams else base)
        ob.keyframe_insert(path, frame=f)
    setattr(ob, path, base)


def stage_screen(bpy):
    """monitor close-ups (reference shots 8 + 11): lamp glowing above-left of the screen, dark wall behind,
    her out of frame"""
    import math
    sc = bpy.context.scene
    marks = sorted((m.frame, m.camera.name if m.camera else "") for m in sc.timeline_markers)
    lamp = bpy.data.objects["DeskLamp"]
    _at_marks(bpy, lamp, "location", SCREEN_CAMS, Vector((0.76, 0.39, 1.20)), marks)
    _at_marks(bpy, lamp, "rotation_euler", SCREEN_CAMS, Euler((0, 0, math.radians(125))), marks)
    for layer in lamp.animation_data.action.layers:        # hold each cut's pose (no drift between cuts)
        for strip in layer.strips:
            for cb in strip.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"
    me = bpy.data.meshes.new("ScreenBackdrop")
    me.from_pydata([(-1.5, 0, -1), (1.5, 0, -1), (1.5, 0, 1), (-1.5, 0, 1)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new("M_Backdrop"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.035, 0.022, 0.020, 1); b.inputs["Roughness"].default_value = 0.9
    me.materials.append(m)
    bd = bpy.data.objects.new("ScreenBackdrop", me); sc.collection.objects.link(bd)
    c = Vector((0.967, 0.102, 1.2)); n = Vector((0.574, 0.819, 0))
    bd.location = c + n * 0.75; bd.rotation_euler = (0, 0, math.radians(-35))
    for f, cam in marks:
        bd.hide_render = cam not in SCREEN_CAMS
        bd.keyframe_insert("hide_render", frame=f)
