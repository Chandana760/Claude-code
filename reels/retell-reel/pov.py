"""Her view of the phone (reference shots 3 and 9): a close phone prop held in her hand in front of the
over-the-shoulder camera, tilted, thumb on the screen, fist + sleeve at the bottom, in a dark brown case.
Visible only in those shots; her own body / phone hide there. Placement is in the camera's local space."""
import math
import bmesh
from mathutils import Matrix, Vector, Euler

# phone pose relative to the POV camera (-Z forward, +Y up)
DIST = 0.44                 # metres in front of the lens
SHIFT = (-0.022, -0.0085)    # raised 11 mm: the phone's bottom rests ON the desk, not inside it (user)     # x (right), y (up) at that distance
TILT = 0                   # top of the phone tipped away from her (deg)
YAW = -6                     # turned to face her (user: "like the phone looking at her"), only a sliver of the side shows
ROLL = -6                   # nearly upright, screen facing her (user: "tilted to right side")
PHONE_W, PHONE_T, PHONE_H = 0.120, 0.012, 0.204   # her phone's proportions (reference)
CASE_COLOR = (0.012, 0.0055, 0.0035)   # very dark warm-brown case: no lit copper band on its sides (reference)
CASE_RIM = 0.008                     # thick case border round the screen (reference)
SCREEN_STRENGTH = 5.6
RECENTS_STRENGTH = 2.4               # the white Recents screen: bright but the list stays readable                # glowing screen: blooms like a lit phone (reference)
# hands in PHONE-local space (-x = right in frame, +y = screen side toward her, z up)
FIST = ((-0.012, -0.004, -0.150), (0.060, 0.048, 0.055), (0, 15, 0))      # right fist under the phone (bottom centre)
THUMB = ((-0.004, 0.022, -0.094), (0.025, 0.019, 0.036), (0, 8, 0))       # thumb up onto the lower screen
FIST_L = ((0.085, 0.004, -0.150), (0.055, 0.050, 0.060), (0, -20, 0))     # her other hand, bottom left (reference)
SLEEVE = ((-0.030, 0.000, -0.185), (-0.050, 0.260, -0.300), 0.072)        # sleeves running out of frame
SLEEVE_L = ((0.110, 0.010, -0.185), (0.090, 0.260, -0.300), 0.072)
# reference: her thumb rests on the lower screen and runs back toward the lens; both sleeves are big soft masses
# filling the bottom of the frame in the foreground
HANDS = [   # her right hand like the reference (user: "looks like a piece is kept"): ONE soft, continuous hand built from
            # merged metaball shapes (no separate balls) -- thumb across the lower screen pointing up-left, the heel of the
            # hand on the lower-right corner, fingers curled round the right edge behind, wrist into the lilac sleeve
            # (kind, p0, p1, radius, 0 skin / 1 sleeve); points in phone-local space
         ("cap", (-0.034, 0.0235, -0.092), (-0.008, 0.0170, -0.072), 0.0165, 0),  # thumb, lying on the screen
         ("cap", (-0.046, 0.030, -0.106), (-0.034, 0.0235, -0.092), 0.0220, 0),    # ball of the thumb
         ("cap", (-0.040, 0.022, -0.120), (-0.068, 0.050, -0.138), 0.0320, 0),     # back of the hand over the corner
         ("cap", (-0.062, 0.002, -0.112), (-0.066, -0.004, -0.086), 0.0160, 0),    # curled fingers round the right edge
         ("cap", (-0.068, 0.050, -0.138), (-0.084, 0.070, -0.152), 0.0260, 0),     # wrist
         ("cap", (-0.082, 0.068, -0.150), (-0.150, 0.150, -0.230), 0.0420, 1),     # lilac sleeve running out of frame
         ("cap", (0.105, 0.055, -0.120), (0.105, 0.055, -0.076), 0.0280, 0),      # her other fist resting at the lower left
         ("cap", (0.110, 0.060, -0.125), (0.170, 0.120, -0.135), 0.0400, 1)]      # its lilac sleeve
STICKY = (0.60, -0.40)                 # orange sticky note on the desk, right of the phone (reference)
GLOW_W = 6.0                          # the screen lights her paws (reference)
KEY_W = 30.0                          # warm orange key from the lower left, lights her hands (reference)
KEY_POS = (0.40, 0.20, 0.30)         # phone-local: x = viewer's left, y = toward the lens, z = up
KEY_COLOR = (1.0, 0.30, 0.08)
KEY_SIZE = 1.0
KEY_AIM = (0.0, -0.30, -0.25)
HAND_W = 40.0                         # warm orange light on her hands from the lower left (reference)
HAND_POS = (0.16, 0.20, -0.04)


def _ellipsoid(bm, centre, radii, rot_deg, mat_index, subdiv=2):
    out = bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    m = Matrix.Translation(Vector(centre)) @ Euler([math.radians(a) for a in rot_deg]).to_matrix().to_4x4() \
        @ Matrix.Diagonal((*radii, 1.0))
    bmesh.ops.transform(bm, matrix=m, verts=out["verts"])
    for f in {f for v in out["verts"] for f in v.link_faces}:
        f.material_index = mat_index


def _blob(bm, centre, axis, r, mat_index):
    """low-poly ellipsoid whose long half-axis is the vector `axis` (in phone-local space)"""
    a = Vector(axis)
    out = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    q = a.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    m = Matrix.Translation(Vector(centre)) @ q @ Matrix.Diagonal((r, r * 0.9, a.length, 1.0))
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


def _screen_material(bpy, src_mat):
    """the phone's live screen images, mapped by UV onto a flat screen (brighter for her view)"""
    tex = next(n for n in src_mat.node_tree.nodes if n.type == "TEX_IMAGE")
    m = bpy.data.materials.new("M_POVScreen"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = tex.image; t.interpolation = "Linear"
    for a in ("frame_duration", "frame_start", "frame_offset", "use_auto_refresh", "use_cyclic"):
        setattr(t.image_user, a, getattr(tex.image_user, a))
    uv = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(uv.outputs["UV"], t.inputs["Vector"])
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Strength"].default_value = SCREEN_STRENGTH
    nt.links.new(t.outputs["Color"], e.inputs["Color"])
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs["Emission"], o.inputs["Surface"])
    return m


def _flat_mat(bpy, name, col, rough=0.55):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    return m



def hand_mesh(bpy, ph, skin, outfit):
    """the hand + sleeve as merged metaballs (one continuous soft shape per material), converted to a mesh in
    phone-local space; hand_finish then faces it low-poly like the rest of the scene"""
    sc = bpy.context.scene
    bm = bmesh.new()
    for mi in (0, 1):
        mb = bpy.data.metaballs.new(f"POVMeta{mi}")
        mb.resolution = mb.render_resolution = 0.0025
        mb.threshold = 0.6
        o = bpy.data.objects.new(f"POVMeta{mi}", mb); sc.collection.objects.link(o)
        o.matrix_world = ph.matrix_world.copy()
        for kind, p0, p1, r, m in HANDS:
            if m != mi:
                continue
            p0, p1 = Vector(p0), Vector(p1)
            e = mb.elements.new(type="CAPSULE")
            e.co = (p0 + p1) / 2; e.radius = r * 1.45; e.stiffness = 2.0
            e.size_x = max((p1 - p0).length / 2, 1e-4)
            e.rotation = Vector((1, 0, 0)).rotation_difference((p1 - p0).normalized()) if (p1 - p0).length > 1e-6 else e.rotation
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        n0 = len(bm.faces)
        bm.from_mesh(me)
        for f in list(bm.faces)[n0:]:
            f.material_index = mi
        bpy.data.objects.remove(o); bpy.data.metaballs.remove(mb); bpy.data.meshes.remove(me)
    hm = bpy.data.meshes.new("POV_Hand"); hm.materials.append(skin); hm.materials.append(outfit)
    bm.to_mesh(hm); bm.free()
    return hm


def hand_finish(hand):
    """low-poly faceting to match her (and Claude's) look: decimate the smooth metaball surface, flat shading"""
    for p in hand.data.polygons:
        p.use_smooth = False
    d = hand.modifiers.new("LowPoly", "DECIMATE"); d.ratio = 0.06

def build(bpy, cam_name="Cam_PhoneOTS"):
    """her phone as in the reference: warm brown case, bright screen, both hands holding it from below"""
    sc = bpy.context.scene
    cam = bpy.data.objects[cam_name]
    W, T, H = PHONE_W, PHONE_T, PHONE_H
    me = bpy.data.meshes.new("POV_Phone")
    cm = _flat_mat(bpy, "M_POVCase", CASE_COLOR, 0.55)   # soft semi-matte case: rounded edges catch a gentle sheen, no copper mirror band
    cb = cm.node_tree.nodes["Principled BSDF"]
    if "Specular IOR Level" in cb.inputs: cb.inputs["Specular IOR Level"].default_value = 0.22
    me.materials.append(cm)
    me.materials.append(_screen_material(bpy, bpy.data.materials["M_RetellPhone"]))
    bm = bmesh.new()
    out = bmesh.ops.create_cube(bm, size=1.0)
    vs = set(out["verts"])
    bmesh.ops.transform(bm, matrix=Matrix.Diagonal((W, T, H, 1)), verts=list(vs))
    # phone-style case (user: "edges are cut"): big rounded corners, then fully rounded sides so the thickness reads as
    # one smooth edge, not a second slab behind the screen
    corner = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).normalized().y) > 0.99]
    bmesh.ops.bevel(bm, geom=corner, offset=0.013, segments=8, profile=0.5, affect="EDGES", clamp_overlap=True)
    rim = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).normalized().y) < 0.01
           and abs(abs(e.verts[0].co.y) - T / 2) < 1e-5 and abs(abs(e.verts[1].co.y) - T / 2) < 1e-5]
    bmesh.ops.bevel(bm, geom=rim, offset=T * 0.42, segments=4, profile=0.5, affect="EDGES", clamp_overlap=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    sw, sh, y = W / 2 - CASE_RIM, H / 2 - CASE_RIM, T / 2 + 0.0006
    # screen quad facing +Y (her side); viewer's right is -X, so u runs from +X to -X
    q = [bm.verts.new(c) for c in ((sw, y, -sh), (-sw, y, -sh), (-sw, y, sh), (sw, y, sh))]
    f = bm.faces.new(q); f.material_index = 1
    f.normal_update()
    if f.normal.y < 0:
        f.normal_flip()
    uvl = bm.loops.layers.uv.new("UVMap")
    for l in f.loops:
        co = l.vert.co
        l[uvl].uv = ((sw - co.x) / (2 * sw), (co.z + sh) / (2 * sh))
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = p.material_index == 0          # sleek smooth-shaded case edges, flat screen
    ph = bpy.data.objects.new("POV_Phone", me); sc.collection.objects.link(ph)
    ph.matrix_world = phone_matrix(cam)
    skin = bpy.data.objects["Human_Hands"].data.materials[0]
    outfit = bpy.data.objects["Human_Body"].data.materials[0]
    hm = hand_mesh(bpy, ph, skin, outfit)
    hand = bpy.data.objects.new("POV_Hand", hm); sc.collection.objects.link(hand)
    hand.parent = ph; hand.matrix_parent_inverse = Matrix.Identity(4)
    hand_finish(hand)
    ld = bpy.data.lights.new("POV_Glow", "POINT"); ld.energy = GLOW_W; ld.color = (1.0, 0.86, 0.66); ld.shadow_soft_size = 0.06
    gl = bpy.data.objects.new("POV_Glow", ld); sc.collection.objects.link(gl)
    gl.parent = ph; gl.location = (0.0, 0.036, -0.030)    # screen light onto her thumb (reference)
    kd = bpy.data.lights.new("POV_Key", "AREA"); kd.energy = KEY_W; kd.color = KEY_COLOR; kd.size = KEY_SIZE
    key = bpy.data.objects.new("POV_Key", kd); sc.collection.objects.link(key)
    key.parent = ph; key.location = KEY_POS
    d = (Vector(KEY_AIM) - Vector(KEY_POS))     # aim at her hands + the desk behind
    key.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    hd = bpy.data.lights.new("POV_HandLight", "POINT"); hd.energy = HAND_W; hd.color = (1.0, 0.45, 0.12); hd.shadow_soft_size = 0.08
    hl = bpy.data.objects.new("POV_HandLight", hd); sc.collection.objects.link(hl)
    hl.parent = ph; hl.location = HAND_POS
    nm = bpy.data.meshes.new("POV_Sticky")
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.0375); bm.to_mesh(nm); bm.free()
    sm = _flat_mat(bpy, "M_POVSticky", (1.0, 0.35, 0.05))
    b = sm.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (1.0, 0.35, 0.05, 1); b.inputs["Emission Strength"].default_value = 0.4
    nm.materials.append(sm)
    st = bpy.data.objects.new("POV_Sticky", nm); sc.collection.objects.link(st)
    st.location = (STICKY[0], STICKY[1], 0.735); st.rotation_euler.z = 0.3
    return [ph, hand, gl, key, st, hl]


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


def keyframe(bpy, pov_obs, pov_cams=("Cam_PhoneOTS", "Cam_CallOTS", "Cam_YesOTS"), also_hide=("Cam_ScreenCU", "Cam_ScreenCU2", "Cam_ScreenCU3")):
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
    em = next(n for n in bpy.data.materials["M_POVScreen"].node_tree.nodes if n.type == "EMISSION")
    for f, c in marks:                             # white Recents list readable (no bloom wash); dark call screen glows bright
        em.inputs["Strength"].default_value = RECENTS_STRENGTH if c == "Cam_PhoneOTS" else SCREEN_STRENGTH
        em.inputs["Strength"].keyframe_insert("default_value", frame=f)
    act = bpy.data.materials["M_POVScreen"].node_tree.animation_data.action
    fcs = list(getattr(act, "fcurves", []) or [])
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                fcs += list(cb.fcurves)
    for fc in fcs:                                 # switch on the cut, no fade between shots
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"


SCREEN_CAMS = ("Cam_ScreenCU", "Cam_ScreenCU2", "Cam_ScreenCU3")


def stage_screen(bpy):
    """monitor close-ups (reference shots 8 + 11): camera dead straight on the screen and level, screen filling the
    width; low-poly lamp head glowing top-left facing the camera; dark wall behind; keyboard centred below; books at
    the right edge of the stand. Cameras and props are keyed per cut (CONSTANT)."""
    import math
    sc = bpy.context.scene
    marks = sorted((m.frame, m.camera.name if m.camera else "") for m in sc.timeline_markers)
    ends = {}
    for i, (f, c) in enumerate(marks):
        ends.setdefault(c, []).append((f, marks[i + 1][0] - 1 if i + 1 < len(marks) else sc.frame_end))
    for nm in SCREEN_LIGHTS_OFF:                   # no purple window spill on the desk in the close-ups (reference: warm desk)
        o = bpy.data.objects.get(nm)
        if o is None:
            continue
        was = {}
        for f, _ in marks:
            sc.frame_set(f); was[f] = o.hide_render
        _drop_hide_keys(o)
        for f, c in marks:
            o.hide_render = True if c in SCREEN_CAMS else was[f]
            o.keyframe_insert("hide_render", frame=f)
    scr = bpy.data.objects["Monitor_Screen"]
    mw = scr.matrix_world
    bb = [mw @ Vector(c) for c in scr.bound_box]
    C = sum(bb, Vector()) / 8
    front = -(mw.to_3x3() @ Vector((0, 1, 0))); front.z = 0; front.normalize()     # screen faces -Y
    sw = max((v - C).dot(front.cross(Vector((0, 0, 1))).normalized()) for v in bb) * 2
    right = Vector((0, 0, 1)).cross(front).normalized()                             # camera's right (looking at the screen)
    if right.dot(Vector((0, 0, 1)).cross(-front)) < 0:
        right = -right
    right = (-front).cross(Vector((0, 0, 1))).normalized()
    up = Vector((0, 0, 1))
    D = SCR_DIST
    lens = 18.0 * (9 / 16) * D / (0.5 * sw / SCR_FILL)
    pitch = math.radians(SCR_PITCH)                           # a touch above, looking down: keyboard + stand in view (reference)
    loc = C + front * (D * math.cos(pitch)) + up * (D * math.sin(pitch))
    rot = (C - loc).to_track_quat("-Z", "Y").to_euler()
    for cn in SCREEN_CAMS:
        cam = bpy.data.objects.get(cn)
        if cam is None:
            continue
        cam.animation_data_clear(); cam.data.animation_data_clear()
        cam.location = loc; cam.rotation_euler = rot
        cam.data.lens = lens; cam.data.shift_x = cam.data.shift_y = 0
        cam.data.dof.use_dof = True; cam.data.dof.focus_distance = D; cam.data.dof.aperture_fstop = 5.6
        for f0, f1 in ends.get(cn, []):                      # gentle push-in through the shot (reference)
            cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f0)
            cam.data.lens = lens * SCR_PUSH; cam.data.keyframe_insert("lens", frame=f1)
        cam.data.lens = lens
    halfh = lambda depth: depth * 18.0 / lens
    halfw = lambda depth: depth * 18.0 * (9 / 16) / lens
    # low-poly lamp head, top-left, opening toward the camera (reference)
    dep = D + 0.18
    head = loc - front * dep + right * (LAMP_NDC[0] * halfw(dep)) + up * (LAMP_NDC[1] * halfh(dep))
    shade = _flat_mat(bpy, "M_LampShade", (0.045, 0.014, 0.005), 0.95)
    bulb = bpy.data.materials.new("M_LampBulb"); bulb.use_nodes = True
    nt = bulb.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.93, 0.80, 1); em.inputs["Strength"].default_value = 18
    oo = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], oo.inputs[0])
    lm = bpy.data.meshes.new("ScreenLamp"); lm.materials.append(shade); lm.materials.append(bulb)
    bm = bmesh.new()
    aim = ((loc + right * 1.1 - up * 0.9) - head).normalized()   # opening toward the lower right: shade seen at 3/4 (reference)
    q = aim.to_track_quat("Z", "Y").to_matrix().to_4x4()
    o = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.035, radius2=0.105, depth=0.12)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(head) @ q @ Matrix.Translation((0, 0, 0.0)), verts=o["verts"])
    o2 = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.038)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(head + aim * 0.062), verts=o2["verts"])
    for f in {f for v in o2["verts"] for f in v.link_faces}:
        f.material_index = 1
    pole_top = head - aim * 0.06
    o3 = bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.011, radius2=0.011, depth=pole_top.z - 0.73)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector((pole_top.x, pole_top.y, (pole_top.z + 0.73) / 2))), verts=o3["verts"])
    bm.to_mesh(lm); bm.free()
    for p in lm.polygons:
        p.use_smooth = False
    lamp = bpy.data.objects.new("ScreenLamp", lm); sc.collection.objects.link(lamp)
    ld = bpy.data.lights.new("ScreenLampLight", "POINT"); ld.energy = LAMP_W; ld.color = (1.0, 0.62, 0.32); ld.shadow_soft_size = 0.05
    ll = bpy.data.objects.new("ScreenLampLight", ld); sc.collection.objects.link(ll)
    ll.location = head - aim * 0.01          # inside the closed hood: the hood itself stays dark orange-brown (reference)
    sb = shade.node_tree.nodes["Principled BSDF"]                      # faceted orange-brown hood, faintly lit (reference)
    sb.inputs["Emission Color"].default_value = (0.55, 0.20, 0.07, 1); sb.inputs["Emission Strength"].default_value = 0.12
    dd = bpy.data.lights.new("ScreenDeskWarm", "POINT"); dd.energy = DESK_W; dd.color = (1.0, 0.36, 0.10); dd.shadow_soft_size = 0.5
    dl = bpy.data.objects.new("ScreenDeskWarm", dd); sc.collection.objects.link(dl)
    dl.location = C + front * 0.45 + up * 0.05 - Vector((0, 0, 0.30))   # warm pool of light on the desk (reference)
    # dark warm wall behind the monitor
    me = bpy.data.meshes.new("ScreenBackdrop")
    me.from_pydata([(-2.0, 0, -1.2), (2.0, 0, -1.2), (2.0, 0, 1.4), (-2.0, 0, 1.4)], [], [(0, 1, 2, 3)])
    me.materials.append(_flat_mat(bpy, "M_Backdrop", (0.030, 0.019, 0.016), 0.9))
    bd = bpy.data.objects.new("ScreenBackdrop", me); sc.collection.objects.link(bd)
    bd.location = C - front * 0.65
    bd.rotation_euler = (0, 0, math.atan2(-front.x, front.y) if False else math.atan2(right.y, right.x))
    for ob in (lamp, ll, bd, dl):
        for f, cam in marks:
            ob.hide_render = cam not in SCREEN_CAMS
            ob.keyframe_insert("hide_render", frame=f)
    mon = bpy.data.materials.get("M_RetellMonitor")            # screen glows brighter in its close-ups (reference)
    em_ = next((n for n in mon.node_tree.nodes if n.type == "EMISSION"), None) if mon else None
    if em_ is not None:
        base = em_.inputs["Strength"].default_value
        for f, cam in marks:
            em_.inputs["Strength"].default_value = base * SCR_GLOW if cam in SCREEN_CAMS else base
            em_.inputs["Strength"].keyframe_insert("default_value", frame=f)
        em_.inputs["Strength"].default_value = base
        for fc in (mon.node_tree.animation_data.action.fcurves if hasattr(mon.node_tree.animation_data.action, "fcurves") else
                   [f for l in mon.node_tree.animation_data.action.layers for st in l.strips for cb in st.channelbags for f in cb.fcurves]):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    return dict(C=C, front=front, right=right)


SCR_DIST = 0.78        # camera distance from the screen
SCR_FILL = 0.985        # screen width / frame width (edges just cropped, reference)
SCR_PUSH = 1.04        # lens push through the shot
LAMP_NDC = (-0.50, 0.40)   # lamp head position in frame (x right, y up, -1..1)
LAMP_W = 8.0
SCR_GLOW = 1.6
SCR_PITCH = 10
DESK_W = 30.0
SCREEN_LIGHTS_OFF = ["Rim_WindowPurple"]
