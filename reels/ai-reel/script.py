""""Why not use AI?" reel. Same desk set, Maya and boxy Claude as the hour reel (night city, big soft bokeh, monitor
with blue code at the left, Claude on the desk at her left hand), laid out like the reference: she holds a white mug in
both hands in her close-ups and the first wide, and puts it down on the desk at "Write him a reply." (wide).
Shots (reference order): her close-up / Claude close-up back and forth, a wide at 'He said, "Why not use AI?..."',
a wide at "Write him a reply.", Claude's close-up for the reply, the wide to end ("Send it.", she smiles).
Claude squints at "That's fair." and at the end of his reply (reference)."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from lines_def import LINES as _DEF
_ACT = {1: 'tilt', 15: 'tilt'}          # user: no small eyes -- Claude acts with moves (hop, tilt, voice bounce)
SCRIPT = [(w, t, sh, _ACT.get(i, 'neutral' if w == 'M' else 'flat'), 0) for i, (w, t, sh, _r, _e) in enumerate(_DEF)]
SMILE_LINES = [19]                      # reference: she smiles at "Send it."
DESK_LAYOUT = {   # reference wide: monitor at the left turned in toward her, mug centre-front, Claude at her left hand
  "Monitor":     ((-0.21, -0.06), 40, (1.18, 1.18, 1.18)),   # forward of her, left of the keyboard (reference)   # left of her arm with a gap, screen fully seen (user + reference)
  "Keyboard":    ((0.42, 0.04), 0, 1.25),
  "Mug":         ((0.30, -0.30), 0, (1.69, 1.69, 1.35)),
  "Mascot_Root": ((0.60, -0.20), None, None),
  "Plant":       ((1.04, 0.12), None, None),        # far right of the desk: seen as the last wide pulls back (reference)
  "City_Near_Buildings":    ((0.0, 2.0), None, None),
  "City_Near_LightsBlue":   ((0.0, 2.0), None, None),
  "City_Near_LightsYellow": ((0.0, 2.0), None, None),
}
RAIN = False
SCREEN = [(0, 0.0, "dash_ref")]            # blue code on the monitor the whole reel (reference)
SCREEN_GLOW = 1.5
MONITOR_LIGHT = (18.0, (0.55, 0.65, 1.0), (0.45, 0.45, 1.20))   # cool light from the screen toward her
MUG_HANDLE_FIX = True
MONITOR_SCREEN_DROP = 0.0
SKY_STOPS = [(0.40, (0.020, 0.030, 0.060)), (0.62, (0.014, 0.022, 0.048)), (0.86, (0.008, 0.012, 0.030))]   # dark navy night (reference)
CITY_GLOW = 4.0
LIGHT_SET = {"Key_DeskWarm": (34, (1.15, -1.7, 2.2), (0.45, 0.25, 1.25)),
             "Key_MayaWarm": (46, (0.95, -1.3, 1.65), (0.45, 0.25, 1.25)),   # warm screen-side key on her face (reference)
             "Practical_DeskLamp": (0, None, None),
             "Rim_MascotWarm": (30, None, None),
             "Rim_WindowPurple": (40, None, None)}
LIGHT_COLORS = {"Key_DeskWarm": (1.0, 0.72, 0.55), "Key_MayaWarm": (1.0, 0.66, 0.48)}
LIGHT_SIZE = {"Key_DeskWarm": 2.2, "Key_MayaWarm": 1.4}
MASCOT_ROT_Z = -13                  # Claude faces the wide camera from her left
MASCOT_SHOT_ROT = {"claude": 0}
MASCOT_ALIVE = True                     # hops as each line starts, bounces with his voice
MASCOT_EYES_FIXED = True                # user: his eyes never shrink
MASCOT_SHOT_POS = {}   # close-up: Claude cheated to his right so her soft shoulder sits at the left edge (reference)   # close-up: square to his camera (reference)
PROP_COLORS = {"M_Char_Outfit": (0.13, 0.085, 0.36), "M_Char_Tee": (0.040, 0.036, 0.020),   # her lavender jacket + dark top (standard look)
               "M_Keycaps": (0.028, 0.028, 0.045), "M_KeycapsAccent": (0.05, 0.05, 0.08),
               "M_WarmWood": (0.13, 0.10, 0.10), "M_WarmWoodDark": (0.06, 0.05, 0.05), "M_DeskFront": (0.035, 0.028, 0.026),   # dark grey-brown desk (reference)
               "M_MonitorPlastic": (0.004, 0.004, 0.005)}
DESK_HIDE = ["Window_Frame", "DeskLamp", "StickyNotes"]
# Mug in both hands (met reel setup, user-approved) until "Write him a reply." (reference), then on the desk
TYPING = ((-0.062, -0.534, 1.03), (0.038, -0.534, 1.03))   # both hands wrap the mug at her centre
TYPING_REACH_ARMS = (0.65, 1.0)
HANDS_DOWN = ((-0.10, -0.46, 0.80), (0.12, -0.46, 0.80))  # after she puts it down: hands rest on the desk
ELBOWS = ((-0.27, -0.22, 0.87), (0.27, -0.21, 0.83))
MUG_HELD_UNTIL = 17
MUG_HELD_SCALE = 0.66
HEAD_YAW = 0
SET_ENV = {"HUMAN_ROT_Z": -2}
STATIC_RIG = True
DESK_EXTEND_LEFT = 0.70            # room for the monitor at the left
DESK_EXTEND_BACK = 0.06
TORSO_DOWN = 0.44
DESK_EXTEND_FRONT = 0.30
DESK_RAISE = -0.02
DESK_EXTEND_RIGHT = 0.35
HEAD_LINE_ROT = {i: (0.0, -0.04, -0.12) for i in range(len(SCRIPT))}   # slight turn to her right, like the reference (user)
PUPIL_LINE = {i: (0.06, -0.02) for i in range(len(SCRIPT))}           # eyes toward Claude (reference)
DESK_PROPS = {
  "DeskFront": ("panel", (0.075, -0.665, 0.34, 2.35, 0.68), 0),
  "CityBokeh": ("bokeh", (0.0, 2.6, 0.0, 44, (-1.6, 2.6), (0.45, 2.6),
                [(1.0, 0.62, 0.20), (1.0, 0.85, 0.55), (1.0, 0.72, 0.36), (0.35, 0.60, 1.0), (1.0, 0.62, 0.20), (0.80, 0.30, 0.30)], 2.4), 0),   # warm yellow, white, red, blue (reference)
}
CAMS = {
  "Cam_Wide":   ((0.30, -1.95, 1.16), (0.34, 0.30, 0.99), 42, 1.4),          # REF wide: her centre, monitor at the left, Claude right
  "Cam_Human":  ((0.44, -1.05, 1.36), (0.49, 0.50, 1.40), 46, 2.2),          # REF her close-up: face centre, headroom for the caption
  "Cam_Mascot": ((0.40, -0.94, 0.96), (0.58, -0.20, 0.86), 38, 1.8),         # REF Claude close-up: low, her body big at the left, face cut at the top-left
}
SHOT_CAM_NAMES = {"wide": "Cam_Wide", "maya": "Cam_Human", "claude": "Cam_Mascot"}
# --- slow push-in on every shot (reference); consecutive lines on the same shot continue one push
_SEGS = [l[2] for l in SCRIPT]
_LENS = {"wide": (42, 43.5), "maya": (50, 53), "claude": (38, 40.5)}
CAM_MOVES = []
_k = 0
while _k < len(_SEGS):
    _j = _k
    while _j + 1 < len(_SEGS) and _SEGS[_j + 1] == _SEGS[_k]: _j += 1
    a, b = _LENS[_SEGS[_k]]; n = _j - _k + 1
    for _m in range(_k, _j + 1):
        CAM_MOVES.append((_m, _SEGS[_m], a + (b - a) * (_m - _k) / n, a + (b - a) * (_m - _k + 1) / n))
    _k = _j + 1
SHOT_HIDE = {"Wall": ["claude"], "Plant": ["claude", "maya"]}        # Claude close-up looks past the window edge: city + bokeh behind him (reference)
EXPOSURE = -0.55
MUG_COLOR = (0.92, 0.92, 0.90)   # white mug (reference)
PAPERS = [((0.30, -0.30), (0.26, 0.17), (0.92, 0.92, 0.90), -3),        # white notepad centre-front (the mug goes on it later)
          ((0.40, -0.40), (0.075, 0.075), (1.0, 0.45, 0.12), 8),        # orange sticky beside it
          ((0.62, -0.50), (0.16, 0.11), (0.90, 0.90, 0.88), -10),       # notepad at the desk front (Claude close-up)
          ((0.70, -0.52), (0.075, 0.075), (1.0, 0.45, 0.12), 6)]


def _mug_hold(bpy, LINES, FPS, CUT_LEAD):
    """The mug in her hands for the first lines, then on the desk (met reel code, user-approved)."""
    from mathutils import Vector
    sc = bpy.context.scene
    sc.frame_set(1)
    # mug: held between her hands (lines 0..MUG_HELD_UNTIL-1), then on the desk where it stood
    mug = bpy.data.objects.get("Mug")
    rest = sc.get("hand_rest")
    hr = bpy.data.objects.get("Human_Root")
    if mug and rest and hr:
        hands_w = [hr.matrix_world @ Vector(r[:3]) for r in rest]
        mid = (hands_w[0] + hands_w[1]) / 2
        desk_loc = mug.location.copy()
        held = mug.matrix_world.translation.copy()
        held = Vector((mid.x, mid.y, mid.z - 0.031))      # mug's middle at the hands' middle: the hands wrap its sides (REF)
        f_put = int(round((LINES[MUG_HELD_UNTIL]["t"] - CUT_LEAD) * FPS)) + 1
        sc0 = mug.scale.copy()
        import math as _m
        rz0 = mug.rotation_euler.z
        mug.rotation_euler.z = rz0 + _m.radians(90); mug.keyframe_insert("rotation_euler", index=2, frame=1)   # handle turned away from the camera (REF: no handle seen)
        mug.keyframe_insert("rotation_euler", index=2, frame=f_put - 1)
        mug.rotation_euler.z = rz0; mug.keyframe_insert("rotation_euler", index=2, frame=f_put)
        mug.location = held; mug.keyframe_insert("location", frame=1)
        mug.scale = sc0 * MUG_HELD_SCALE; mug.keyframe_insert("scale", frame=1)
        mug.keyframe_insert("location", frame=f_put - 1); mug.keyframe_insert("scale", frame=f_put - 1)
        mug.location = desk_loc; mug.keyframe_insert("location", frame=f_put)
        mug.scale = sc0; mug.keyframe_insert("scale", frame=f_put)
        for fc in (mug.animation_data.action.fcurves if hasattr(mug.animation_data.action, "fcurves") else []):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
        sc["mug_held_frames"] = [1, f_put - 1]
        # her hands come down onto the desk when the mug is put down (shape key on both forearms + hands)
        import bmesh
        E = [Vector(e) for e in ELBOWS]
        for ob in (bpy.data.objects["Human_Body"], bpy.data.objects["Human_Hands"]):
            bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
            comps, seen = [], set()
            for v in bm.verts:
                if v.index in seen: continue
                st, comp = [v], []
                seen.add(v.index)
                while st:
                    x = st.pop(); comp.append(x.index)
                    for e in x.link_edges:
                        o = e.other_vert(x)
                        if o.index not in seen: seen.add(o.index); st.append(o)
                comps.append(comp)
            cos = [v.co.copy() for v in bm.verts]; bm.free()
            if not ob.data.shape_keys:
                ob.shape_key_add(name="Basis", from_mix=False)
            kb = ob.shape_key_add(name="Hands_Down", from_mix=False)
            for k, r in enumerate(rest):
                hc, e = Vector(r[:3]), E[k]
                q = (hc - e).rotation_difference(Vector(HANDS_DOWN[k]) - e)
                mid = (hc + e) / 2
                best = None
                for comp in comps:
                    c = sum((cos[i] for i in comp), Vector()) / len(comp)
                    d = (c - (hc if ob.name == "Human_Hands" else mid)).length
                    if ob.name != "Human_Body" or max((cos[i] - c).dot((hc - e).normalized()) for i in comp) > 0.08:
                        if best is None or d < best[0]: best = (d, comp)
                for i in best[1]:
                    kb.data[i].co = e + q @ (cos[i] - e)
            kb.value = 0.0; kb.keyframe_insert("value", frame=f_put - 1)
            kb.value = 1.0; kb.keyframe_insert("value", frame=f_put)



def POST_BUILD(bpy, LINES, FPS, CUT_LEAD):
    import os, sys, math
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    sc = bpy.context.scene
    _mug_hold(bpy, LINES, FPS, CUT_LEAD)
    _desk_props(bpy)
    _blue_screen(bpy)
    _drift(bpy, LINES)
    ph = None               # her phone: matte flat slab (look reel phone, user-approved)
    if ph:
        for sl in ph.material_slots:
            m = sl.material
            if m and m.use_nodes and "Screen" not in m.name:
                b = m.node_tree.nodes.get("Principled BSDF")
                if b:
                    b.inputs["Roughness"].default_value = 0.85; b.inputs["Metallic"].default_value = 0.0
                    if "Specular IOR Level" in b.inputs: b.inputs["Specular IOR Level"].default_value = 0.25
                    if "Coat Weight" in b.inputs: b.inputs["Coat Weight"].default_value = 0.0
        for md in ph.modifiers:
            if md.type == "BEVEL": md.width = 0.002; md.segments = 1
    mp = bpy.data.materials.get("M_MonitorPlastic")
    if mp and mp.node_tree.nodes.get("Principled BSDF"):
        _b = mp.node_tree.nodes["Principled BSDF"]
        _b.inputs["Specular IOR Level"].default_value = 0.03; _b.inputs["Roughness"].default_value = 1.0
    mc = bpy.data.materials.get("M_WhiteCeramic")
    if mc and mc.node_tree.nodes.get("Principled BSDF"):
        mc.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*MUG_COLOR, 1.0)
    mroot = bpy.data.objects["Mascot_Root"]
    sc.frame_set(1)
    top = mroot.matrix_world.translation.z
    for k, ((x, y), (w, d), col, rz) in enumerate(PAPERS):   # papers and orange stickies on the desk (reference)
        me = bpy.data.meshes.new(f"Paper{k}")
        h = 0.0015
        vs = [(sx * w / 2, sy * d / 2, sz * h) for sz in (0, 1) for sy in (-1, 1) for sx in (-1, 1)]
        me.from_pydata(vs, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        ob = bpy.data.objects.new(f"Paper{k}", me); sc.collection.objects.link(ob)
        ob.location = (x, y, top + 0.0005 + 0.0016 * k); ob.rotation_euler = (0, 0, math.radians(rz))
        mt = bpy.data.materials.new(f"M_Paper{k}"); mt.use_nodes = True
        bb = mt.node_tree.nodes["Principled BSDF"]; bb.inputs["Base Color"].default_value = (*col, 1.0)
        bb.inputs["Roughness"].default_value = 0.85
        me.materials.append(mt)
    ng = bpy.data.node_groups.new("RefBloom", "CompositorNodeTree")   # lit screen and city lights bloom softly
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    gi, go, gl = ng.nodes.new("CompositorNodeRLayers"), ng.nodes.new("NodeGroupOutput"), ng.nodes.new("CompositorNodeGlare")
    gl.inputs["Type"].default_value = "Bloom"; gl.inputs["Threshold"].default_value = 2.2
    gl.inputs["Strength"].default_value = 0.45; gl.inputs["Size"].default_value = 0.45
    ng.links.new(gi.outputs["Image"], gl.inputs["Image"]); ng.links.new(gl.outputs[0], go.inputs[0])
    sc.compositing_node_group = ng; sc.render.use_compositing = True; sc.render.compositor_device = "CPU"
    c = bpy.data.objects["Cam_Human"].data                 # her close-up: focus on her face
    hd = bpy.data.objects.get("Human_Head")
    if hd:
        c.dof.focus_object = hd; c.dof.aperture_fstop = 2.2


# --- camera moves through every shot (reference): each shot drifts from a start pose to an end pose
# (offset of the camera position, offset of its aim), eased. Her and Claude's close-ups creep in; the first wide
# pushes in and pans right; "Write him a reply." creeps in; the last wide pulls back to show the whole desk.
SHOT_DRIFT = {"maya": ((-0.03, (0, 0, 0)), (0.04, (0, 0, 0))),      # a number: creep straight along the view (framing holds)
              "claude": ((-0.03, (0, 0, 0)), (0.04, (0, 0, 0)))}
LINE_DRIFT = {6: (((-0.04, -0.10, 0.0), (-0.03, 0, 0)), ((0.0, 0.0, 0.0), (0.0, 0, 0))),   # push in, monitor stays in frame (user)
              17: (((0.0, -0.04, 0.0), (0, 0, 0)), ((0.0, 0.03, 0.0), (0, 0, 0))),
              19: (((0.0, 0.0, 0.0), (0, 0, 0)), ((-0.10, -0.50, 0.0), (-0.02, 0, -0.02)))}


def _drift(bpy, LINES):
    from mathutils import Vector
    sc = bpy.context.scene
    ms = sorted(sc.timeline_markers, key=lambda m: m.frame)
    last = sc.frame_end
    for k, m in enumerate(ms):
        i = int(m.name[:2]); shot = m.name[3:]; cam = m.camera
        spec = CAMS.get(SHOT_CAM_NAMES.get(shot, ""))
        mv = LINE_DRIFT.get(i) or SHOT_DRIFT.get(shot)
        if not spec or not mv: continue
        f0 = m.frame; f1 = (ms[k + 1].frame - 1) if k + 1 < len(ms) else last
        for f, (dl, dt) in ((f0, mv[0]), (f1, mv[1])):
            tgt = Vector(spec[1]) + Vector(dt)
            if isinstance(dl, (int, float)):
                loc = Vector(spec[0]) + (Vector(spec[1]) - Vector(spec[0])).normalized() * dl
            else:
                loc = Vector(spec[0]) + Vector(dl)
            cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
            cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    for cam in {m.camera for m in ms}:
        ad = cam.animation_data
        if ad and ad.action:
            import __main__
            for fc in __main__.all_fcurves(ad.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"; kp.easing = "AUTO"


def _desk_props(bpy):
    import math
    sc = bpy.context.scene
    top = bpy.data.objects["Mascot_Root"].matrix_world.translation.z
    def slab(name, size, loc, rz, col, rough=0.6):
        w, d, h = size
        me = bpy.data.meshes.new(name)
        vs = [(sx * w / 2, sy * d / 2, sz * h) for sz in (0, 1) for sy in (-1, 1) for sx in (-1, 1)]
        me.from_pydata(vs, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
        ob.location = (loc[0], loc[1], top + loc[2]); ob.rotation_euler = (0, 0, math.radians(rz))
        mt = bpy.data.materials.new("M_" + name); mt.use_nodes = True
        b = mt.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1.0)
        b.inputs["Roughness"].default_value = rough
        me.materials.append(mt)
        return ob
    slab("DeskPhone", (0.075, 0.150, 0.009), (0.02, -0.24, 0.0005), 12, (0.012, 0.012, 0.016), 0.45)   # phone face down, left of the notepad (reference)
    slab("DeskPen", (0.008, 0.150, 0.008), (0.31, -0.29, 0.0040), -62, (0.02, 0.02, 0.025), 0.4)        # pen across the notepad (reference)


def _blue_screen(bpy):
    """Reference monitor: saturated blue page, light-blue bars top right, white bars lower left."""
    import os
    from PIL import Image, ImageDraw
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screen", "state_000.png")
    W, H = Image.open(p).size
    im = Image.new("RGB", (W, H), (40, 58, 150)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, int(H * 0.12)), fill=(58, 80, 172))
    d.rectangle((int(W * 0.42), int(H * 0.24), int(W * 0.92), int(H * 0.35)), fill=(120, 172, 250))
    d.rectangle((int(W * 0.55), int(H * 0.41), int(W * 0.92), int(H * 0.50)), fill=(120, 172, 250))
    d.rectangle((int(W * 0.06), int(H * 0.60), int(W * 0.52), int(H * 0.71)), fill=(232, 236, 248))
    d.rectangle((int(W * 0.06), int(H * 0.77), int(W * 0.32), int(H * 0.86)), fill=(232, 236, 248))
    im.save(p)
    for img in bpy.data.images:
        if img.filepath and "screen" in img.filepath:
            img.reload()
