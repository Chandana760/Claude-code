""""I said one hour" reel. Same desk set, Maya and boxy Claude as the look reel, laid out like the reference:
night city behind her (dark navy sky, lit windows, big soft bokeh), monitor with blue code on the left, white mug on
papers centre-front, Claude on the desk to her left (screen right). She picks up her phone at "My lead replied."
Shots (reference order): her close-up / Claude close-up back and forth, a wide at "They want an update", a wide at
"You've been working on it...", her close-up with the phone for the lead's reply, the wide to end."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from lines_def import LINES as _DEF
SCRIPT = [(w, t, sh, ('gesture' if i == 10 else 'flat'), 0) for i, (w, t, sh, _r, _e) in enumerate(_DEF)]
SMILE_LINES = []
SAD_LINES = {10: 0.6, 11: 0.5}          # her mouth turns down (reference: "Just say it's not fixed" / "Why do I always...")
ARM_RAISE = (-0.02, -0.52, 1.12)        # hand lifts palm-up in front of her chest, left of centre (reference)
DESK_LAYOUT = {   # reference wide: monitor at the left turned in toward her, mug centre-front, Claude at her left hand
  "Monitor":     ((-0.08, 0.00), 58, (1.22, 1.22, 1.22)),
  "Keyboard":    ((0.42, 0.04), 0, 1.25),
  "Mug":         ((0.30, -0.30), 0, (1.69, 1.69, 1.35)),
  "Mascot_Root": ((0.72, -0.10), None, None),
  "City_Near_Buildings":    ((0.0, 2.0), None, None),
  "City_Near_LightsBlue":   ((0.0, 2.0), None, None),
  "City_Near_LightsYellow": ((0.0, 2.0), None, None),
}
RAIN = False
SCREEN = [(0, 0.0, "code")]            # blue code on the monitor the whole reel (reference)
SCREEN_GLOW = 2.4
MONITOR_LIGHT = (18.0, (0.55, 0.65, 1.0), (0.45, 0.45, 1.20))   # cool light from the screen toward her
MUG_HANDLE_FIX = True
MONITOR_SCREEN_DROP = 0.07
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
MASCOT_SHOT_POS = {"claude": (0.88, -0.22)}   # close-up: Claude cheated to his right so her soft shoulder sits at the left edge (reference)   # close-up: square to his camera (reference)
PROP_COLORS = {"M_Char_Outfit": (0.13, 0.085, 0.36), "M_Char_Tee": (0.040, 0.036, 0.020),   # her lavender jacket + dark top (standard look)
               "M_Keycaps": (0.028, 0.028, 0.045), "M_KeycapsAccent": (0.05, 0.05, 0.08),
               "M_WarmWood": (0.13, 0.10, 0.10), "M_WarmWoodDark": (0.06, 0.05, 0.05), "M_DeskFront": (0.035, 0.028, 0.026),   # dark grey-brown desk (reference)
               "M_MonitorPlastic": (0.004, 0.004, 0.005)}
DESK_HIDE = ["Window_Frame", "DeskLamp", "StickyNotes", "Plant"]
# Phone in her right hand from "My lead replied." to the end (reference)
PHONE_TARGET = (-0.06, -0.50, 1.11)     # phone held left of centre, up near her chin (reference)
PHONE_REACH = 0.82
PHONE_OFFSET = (0.025, -0.020, 0.060)   # LOCKED (user: "perfect" in the look reel)
PHONE_ROT = (38, 0, 6)                  # LOCKED
PHONE_HAND_SCALE = 0.85
PHONE_PLAIN = True
PHONE_COLOR = (0.045, 0.036, 0.040)
PHONE_SIZE = (0.117, 0.016, 0.207)
HEAD_PHONE_PITCH = 4
HEAD_YAW_PHONE = 6
HEAD_YAW = 0
SET_ENV = {"HUMAN_ROT_Z": -2}
STATIC_RIG = True
PUPIL_PHONE_DZ = -0.030                # reading the phone (reference)
PUPIL_PHONE_DX = -0.006
PHONE_GLOW = (0.85, 0.90, 1.0, 14.0)   # cool-white screen light on her face from below (reference)
PHONE_GLOW_LOC = (0.0, 0.14, 0.03)
PHONE_FROM = 15
PHONE_UNTIL = 99
PHONE_HIDE_SHOTS = []
DESK_EXTEND_LEFT = 0.70            # room for the monitor at the left
DESK_EXTEND_BACK = 0.06
TORSO_DOWN = 0.44
DESK_EXTEND_FRONT = 0.30
DESK_RAISE = -0.02
DESK_EXTEND_RIGHT = 0.35
HEAD_LINE_ROT = {i: (0.0, -0.04, -0.10) for i in range(len(SCRIPT))}   # face a touch toward screen left (reference)
PUPIL_LINE = {i: (-0.05, -0.03) for i in range(len(SCRIPT))}           # eyes down-left, toward the screen (reference)
DESK_PROPS = {
  "DeskFront": ("panel", (0.075, -0.665, 0.34, 2.35, 0.68), 0),
  "CityBokeh": ("bokeh", (0.0, 2.6, 0.0, 44, (-1.6, 2.6), (0.45, 2.6),
                [(1.0, 0.62, 0.20), (1.0, 0.85, 0.55), (1.0, 0.72, 0.36), (0.35, 0.60, 1.0), (1.0, 0.62, 0.20), (0.80, 0.30, 0.30)], 2.4), 0),   # warm yellow, white, red, blue (reference)
}
CAMS = {
  "Cam_Wide":   ((0.36, -2.05, 1.26), (0.40, 0.30, 1.05), 38, 1.4),          # REF wide: her centre, monitor at the left, Claude right
  "Cam_Human":  ((0.40, -1.05, 1.34), (0.45, 0.50, 1.43), 46, 2.2),          # REF her close-up: face centre, headroom for the caption
  "Cam_Mascot": ((0.84, -1.45, 1.00), (0.86, -0.22, 0.87), 70, 1.6),         # REF Claude close-up: her soft shoulder at the left
}
SHOT_CAM_NAMES = {"wide": "Cam_Wide", "maya": "Cam_Human", "claude": "Cam_Mascot"}
# --- slow push-in on every shot (reference); consecutive lines on the same shot continue one push
_SEGS = [l[2] for l in SCRIPT]
_LENS = {"wide": (38, 41), "maya": (46, 49), "claude": (70, 74)}
CAM_MOVES = []
_k = 0
while _k < len(_SEGS):
    _j = _k
    while _j + 1 < len(_SEGS) and _SEGS[_j + 1] == _SEGS[_k]: _j += 1
    a, b = _LENS[_SEGS[_k]]; n = _j - _k + 1
    for _m in range(_k, _j + 1):
        CAM_MOVES.append((_m, _SEGS[_m], a + (b - a) * (_m - _k) / n, a + (b - a) * (_m - _k + 1) / n))
    _k = _j + 1
SHOT_HIDE = {"Mug": ["claude"]}
EXPOSURE = -0.55
MUG_COLOR = (0.92, 0.92, 0.90)   # white mug (reference)
PAPERS = [((0.30, -0.30), (0.20, 0.27), (0.92, 0.92, 0.90), -4),        # white sheet under the mug
          ((0.40, -0.40), (0.075, 0.075), (1.0, 0.45, 0.12), 8),        # orange sticky beside it
          ((0.62, -0.50), (0.16, 0.11), (0.90, 0.90, 0.88), -10),       # notepad at the desk front (Claude close-up)
          ((0.70, -0.52), (0.075, 0.075), (1.0, 0.45, 0.12), 6)]


def POST_BUILD(bpy, LINES, FPS, CUT_LEAD):
    import os, sys, math
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    sc = bpy.context.scene
    ph = bpy.data.objects.get("Phone")               # her phone: matte flat slab (look reel phone, user-approved)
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
    import ref_phone
    ref_phone.restyle(bpy, PHONE_SIZE)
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
