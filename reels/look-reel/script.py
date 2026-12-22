""""I'll go where you look" reel (Glance widget). Same desk set and phone as the Retell reel, laid out like the reference:
Claude front-left on the desk, pink mug centre, Codex front-right, monitor (blue code screen) on the right; she holds her
phone the whole time; dusk window (pink horizon, purple sky, lit city windows).
Shots (reference order): wide, claude/maya back and forth (cut-off answers), phone POV (Home Screen -> widget -> live ->
chart), claude, maya, claude, wide, codex close-up, phone POV (Glance share page), maya, claude."""
SCRIPT = [   # (who, text, shot, act, unused): the user's script (Dec 22); timing comes from the voice takes (voices.py)
  ('M', "Claude, how many leads came in yesterday?", 'wide', 'flat', 0),        # 0
  ('C', "You had forty-two—", 'claude', 'bounce', 0),                      # 1
  ('M', "How much did we spend on ads?", 'maya', 'flat', 0),                    # 2
  ('C', "₹8,500—", 'claude', 'bounce', 0),                            # 3
  ('M', "How many converted?", 'maya', 'flat', 0),                              # 4
  ('C', "Sev—", 'claude', 'bounce', 0),                                    # 5
  ('M', "When's my next call?", 'maya', 'flat', 0),                             # 6
  ('C', "You ask me the same four things every morning.", 'claude', 'bounce', 0),   # 7
  ('M', "And every morning I forget to open you.", 'maya', 'flat', 0),         # 8
  ('C', "I noticed. Fine, I'll go where you actually look.", 'claude', 'bounce', 0),   # 9
  ('M', "Where's that?", 'maya', 'flat', 0),                                    # 10
  ('M', "You're on my Home Screen.", 'phone', 'flat', 0),                       # 11 her view: Home Screen
  ('C', "I made a widget.", 'phone', 'bounce', 0),                              # 12 the widget appears
  ('C', "It's connected to your lead tracker.", 'phone2', 'bounce', 0),         # 13 Live
  ('M', "Wait, now it's a chart.", 'phone2', 'surprised', 0),                   # 14 it turns into a chart
  ('C', "You got numbers. Numbers get a chart.", 'claude', 'bounce', 0),        # 15
  ('M', "What did you even use?", 'maya', 'flat', 0),                           # 16 (her line, as in the reference)
  ('C', "Glance.", 'claude', 'bounce', 0),                                      # 17
  ('M', "Oh, I love this already!", 'wide', 'flat', 0),                         # 18
  ('X', "Can I have that widget?", 'codex', 'flat', 0),                         # 19
  ('C', "Shared it. Subscribe.", 'share', 'bounce', 0),                         # 20 Glance page: shared, Subscribe
  ('M', "So now I'll look at you more than Instagram.", 'maya', 'flat', 0),     # 21
  ('C', "That was the plan.", 'claude', 'bounce', 0),                           # 22
]
SMILE_LINES = [18, 21]
DESK_LAYOUT = {   # solved from the reference wide (shot 9) through Cam_Wide: each prop sits where the video has it
  "Monitor":     ((1.08, -0.06), -66, (1.22, 1.22, 1.22)),   # reference wide: standing on the desk right beside her, turned in toward her, base flat on the desk
  "Keyboard":    ((0.58, 0.04), -8, 1.25),   # dark keyboard across her front, behind the mug
  "Mug":         ((0.62, -0.24), 0, (1.69, 1.69, 1.35)),   # white mug centre-front on the notepad, handle to the left (user spec)
  "StickyNotes": ((0.60, -0.37), 4, (1.85, 1.25, 1.0)),    # white notepad under/in front of the mug, yellow sticky on its right
  "Mascot_Root": ((0.31, -0.22), None, None),   # forward on the desk like the reference, well clear of the edge
  "DeskLamp":    ((1.30, 0.40), 200, None),   # small warm lamp behind the monitor (reference)   # Claude right of the mug, in front of her left hand
  "City_Near_Buildings":    ((0.0, 2.0), None, None),   # near city block pushed back ~2 m: no rooftop "box" behind her head,
  "City_Near_LightsBlue":   ((0.0, 2.0), None, None),   # it blurs into the night skyline instead (reference)
  "City_Near_LightsYellow": ((0.0, 2.0), None, None),
  }
# Standard set look (purple window, lights, monitor, lamp, plant) is kept as is; only rain is added on the glass
RAIN = False
SCREEN_GLOW = 2.2                      # dim screen with a soft glow (reference)
MONITOR_LIGHT = (16.0, (0.55, 0.65, 1.0), (0.45, 0.45, 1.20))   # dim blue light from the screen toward her
MUG_HANDLE_FIX = True                  # one-piece handle: no black spots where boxes overlapped
MONITOR_SCREEN_DROP = 0.07             # short neck: big screen sits low over its base, top at her eye level (reference)
RAIN_STRENGTH = 3.0                # clearly visible white streaks falling past the window (reference)
RAIN_OPACITY = 0.9
RAIN_STREAKS = (85, 90, 200, 3)    # fewer, longer, thicker streaks like the reference
SKY_STOPS = [(0.0, (1.0, 0.36, 0.28)), (0.63, (1.0, 0.20, 0.42)), (0.68, (0.82, 0.10, 0.60)), (0.74, (0.36, 0.04, 0.56)), (1.0, (0.08, 0.02, 0.24))]   # dusk: hot pink horizon -> magenta -> deep purple (reference)
LIGHT_SET = {"Key_DeskWarm": (60, (1.15, -1.7, 2.2), (0.45, 0.25, 1.25)),
             "Key_MayaWarm": (190, (-0.45, -1.3, 1.75), (0.45, 0.25, 1.25)),   # warm sunset key on her face (reference)
             "Practical_DeskLamp": (0, None, None),                         # small lamp glowing behind the monitor (reference)
             "Rim_MascotWarm": (45, None, None),
             "Rim_WindowPurple": (70, None, None)}
LIGHT_COLORS = {"Key_DeskWarm": (1.0, 0.70, 0.52), "Key_MayaWarm": (1.0, 0.70, 0.56)}   # soft warm-peach dusk light, not orange (reference face)
LIGHT_SIZE = {"Key_DeskWarm": 2.2, "Key_MayaWarm": 1.6}    # big soft sources: soft natural shadows
MASCOT_ROT_Z = 30                   # Claude faces the wide camera
MASCOT_SHOT_ROT = {"claude": 22}   # turned to his right like the reference
MASCOT_SHOT_POS = {"claude": (0.20, -0.40)}   # close-up: Claude cheated forward on the desk, her soft behind at the right (reference)   # close-up: Claude square to the camera (reference)
PROP_COLORS = {"M_Char_Outfit": (0.13, 0.085, 0.36), "M_Char_Tee": (0.040, 0.036, 0.020),   # pink-lilac jacket (image 235) + dark olive top
               "M_NoteOrange": (1.0, 0.80, 0.12), "M_Paper": (0.92, 0.92, 0.90),   # yellow sticky, white notepad
               "M_Keycaps": (0.028, 0.028, 0.045), "M_KeycapsAccent": (0.05, 0.05, 0.08),   # dark navy keyboard (reference)
               "M_WarmWood": (0.16, 0.115, 0.105), "M_WarmWoodDark": (0.075, 0.055, 0.05), "M_DeskFront": (0.045, 0.032, 0.028),   # grey-brown desk like the reference (sampled), not orange wood
               "M_MonitorPlastic": (0.004, 0.004, 0.005)}   # solid dark charcoal monitor casing
DESK_HIDE = ["Window_Frame", "DeskLamp", "StickyNotes"]   # no lamp; deep box frame replaced by thin glass-wall bars (reference)           # no lamp on the desk (reference)
# Phone in her right hand (screen-left) until the cut to line 14 (reference: she puts it away)
PHONE_TARGET = (0.16, -0.50, 1.09)     # fist at her chest, right of centre (reference close-up)
PHONE_REACH = 0.82                      # forearm foreshortened so the hand comes in close to her chest
PHONE_OFFSET = (0.025, -0.020, 0.060)   # LOCKED (user: "perfect"): fist under the phone's bottom edge
PHONE_ROT = (38, 0, 6)                  # LOCKED (user: "perfect"): tipped back so the screen faces her
PHONE_HAND_SCALE = 0.85                 # her own fist under the phone's lower-left corner (reference)
PHONE_PLAIN = True                   # clean flat back: no camera bump      # phone centred above her fist, hand tucked low behind it (reference)
PHONE_COLOR = (0.045, 0.036, 0.040)   # warm brown case like hers (reference), not black
PHONE_SIZE = (0.117, 0.016, 0.207)   # reference phone proportions (w/h 0.56, a little thick)
HEAD_PHONE_PITCH = 4                  # head tipped toward the phone at her chest as she reads it out (reference)
HEAD_YAW_PHONE = 16                     # face square to the camera, a touch screen-right (reference)
HEAD_YAW = 0                           # face square to the camera like the reference (no turn to screen right)
SET_ENV = {"HUMAN_ROT_Z": -2}   # her own look and the original boxy Claude; body square to the camera like the reference
STATIC_RIG = True                      # head locked straight, Claude grounded and still (no hops)
PUPIL_PHONE_DZ = -0.022                # eyes near the middle of the glasses, a touch down (reference)
PUPIL_PHONE_DX = -0.010                # ...and a touch toward the phone (screen left)
PHONE_GLOW = (1.0, 0.86, 0.80, 20.0)   # pale screen glow on her face from below (reference: near-white, slightly warm)
PHONE_GLOW_LOC = (0.0, 0.14, 0.03)     # above the phone's top edge, clear of her sleeve, facing her face
DESK_EXTEND_LEFT = 0.40            # room on the left for Claude at the desk front
PHONE_FROM = 0                     # phone in her hand the whole reel (reference)
PHONE_UNTIL = 99
PHONE_HIDE_SHOTS = []
DESK_EXTEND_BACK = 0.06            # desk back edge meets her jacket: she sits right up at the table (image 245)
TORSO_DOWN = 0.44                  # jacket + top continue down to the chair seat behind the desk edge (sitting, not a bust on the desk)
DESK_EXTEND_FRONT = 0.30           # desk front edge ~0.65 m in front of her (reference wide)
DESK_RAISE = -0.02                 # desk top cuts her at the elbows (user line, image 246)
DESK_EXTEND_RIGHT = 0.55           # monitor on the right (reference)
# Head faces the camera, a touch toward screen-left (her right) like the reference; lower hz = more to screen-left
# Pose B (lines 0-13, phone up): head ~10 deg down to the phone; Pose A (14+): level, eyes slightly down to the desk
HEAD_LINE_ROT = {i: (0.0, -0.06, 0.12) for i in range(23)}     # facing the camera (reference)
PUPIL_LINE = {i: (-0.04, -0.02) for i in range(23)}            # eyes a touch toward Claude (screen left)
DESK_PROPS = {
  "DeskFront": ("panel", (0.075, -0.665, 0.34, 2.35, 0.68), 0),  # closed desk front: no legs or chair under it (reference)
  "GlassBars": ("glasswall", (0.0, 1.30, 0.0, (-1.05, -0.20, 0.85, 1.70), (1.95,), (-1.1, 1.1), (0.95, 2.75), 0.95), 0),   # thin black mullions
  "CityBokeh": ("bokeh", (0.0, 2.6, 0.0, 14, (-1.4, 2.0), (0.9, 2.5), [(1.0, 0.42, 0.054), (0.198, 0.138, 0.855)], 2.5), 0),   # #FFAE42 amber + #7B68EE lavender windows
}
# Cameras (1080x1920, 24 fps). Standard desk cameras (4-tuples) + this episode's own angles (6-tuples)
CAMS = {
  "Cam_Wide":   ((0.50, -2.80, 1.32), (0.60, 0.30, 1.05), 51, 2.2),          # REF wide: her centre-left, Claude front-left, Codex front-right
  "Cam_Human":  ((0.46, -1.05, 1.30), (0.45, 0.50, 1.36), 46, 2.2),          # REF her close-up: face centre, phone at her chest
  "Cam_Mascot": ((0.30, -1.10, 0.87), (0.20, -0.40, 0.97), 44, 2.2),         # REF Claude close-up at desk level, her soft behind at the right
  "codex":  ("Cam_CodexCU", (0.96, -1.12, 0.86), (0.90, -0.32, 0.95), 44, 2.2, (0.90, -0.32, 0.86)),   # REF Codex close-up, her + mug soft behind
  "phone":  ("Cam_PhoneOTS", (0.36, 0.32, 0.978), (0.40, -0.10, 0.838), 30, 2.8, (0.33, 0.035, 0.846)),   # her view: phone in her hand, close
  "phone2": ("Cam_PhoneOTS2", (0.36, 0.32, 0.978), (0.40, -0.10, 0.838), 30, 2.8, (0.33, 0.035, 0.846)),  # same view, a little wider (reference)
  "share":  ("Cam_ShareOTS", (0.36, 0.32, 0.978), (0.40, -0.10, 0.838), 30, 2.8, (0.33, 0.035, 0.846)),   # her view: the Glance page
}
SHOT_CAM_NAMES = {"wide": "Cam_Wide", "maya": "Cam_Human", "claude": "Cam_Mascot"}
# Slow push-in on every shot like the reference; her phone view pushes in gently, the second phone angle starts wider
_W, _H, _C, _X = (51, 56), (50, 55), (44, 50), (44, 50)
_SHOTS = [l[2] for l in SCRIPT]
_LENS = {"wide": _W, "maya": _H, "claude": _C, "codex": _X}
CAM_MOVES = [(i, sh, *_LENS[sh]) for i, sh in enumerate(_SHOTS) if sh in _LENS] + \
            [(11, "phone", 34, 37), (12, "phone", 37, 40), (13, "phone2", 26, 28), (14, "phone2", 28, 31), (20, "share", 30, 38)]
CUT_EARLY = {}
CAM_PATH = {}
# Her view of the phone: monitor top-left, keyboard right of the phone (Retell reel set-up the user approved)
_POV_SET = {"Monitor": ((0.66, -0.52), 162, (1.0, 1.0, 1.0)), "Keyboard": ((0.25, -0.30), -30, (1.0, 1.0, 0.5))}
_POV = ["phone", "phone2", "share"]
SHOT_XFORM = {sh: _POV_SET for sh in _POV}
_HEAD = ["Human_Head", "Human_HeadMesh", "Human_Hair", "Human_Glasses", "Human_Lashes", "Human_Eyebrows", "Human_Eyelids",
         "Human_Pupils", "Human_EyeWhites", "Human_Mouth", "Human_Blush", "Human_Neck"]
SHOT_HIDE = {"Mug": ["claude"] + _POV, "Monitor": ["maya"], "Mascot_Root": _POV, **{n: _POV for n in _HEAD}}
EXPOSURE = -0.40
POV_CAM_ROLL = {}
CODEX_AT = (0.90, -0.30)     # Codex front-right on the desk, in front of the monitor (reference wide)
CODEX_ROT_Z = -12            # turned a little toward the wide camera
MUG_COLOR = (0.95, 0.52, 0.62)   # light pink mug (reference)
STICKIES = [((0.47, -0.55), (1.0, 0.82, 0.16), -6), ((0.93, -0.58), (1.0, 0.48, 0.14), 5)]   # yellow + orange notes at the desk front
PHONE_STATES = [(12, 0.10, "widget"), (13, 0.10, "live"), (14, 0.70, "chart"), (20, 0.30, "share")]


def POST_BUILD(bpy, LINES, FPS, CUT_LEAD):
    import os, sys, math
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    sc = bpy.context.scene
    ph = bpy.data.objects.get("Phone")               # her phone: matte flat slab (Retell reel phone, user-approved)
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
    mc = bpy.data.materials.get("M_WhiteCeramic")    # light pink mug (reference)
    if mc and mc.node_tree.nodes.get("Principled BSDF"):
        mc.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*MUG_COLOR, 1.0)
    import ref_phone
    ref_phone.restyle(bpy, PHONE_SIZE)
    import screens
    screens.install(bpy, LINES, FPS, here, sc.frame_end, PHONE_STATES)
    import pov                                       # her view of the phone: phone in her hand, thumb on the screen
    obs = pov.build(bpy, "Cam_PhoneOTS")
    pov.keyframe(bpy, obs, pov_cams=("Cam_PhoneOTS", "Cam_PhoneOTS2", "Cam_ShareOTS"), also_hide=())
    for cn in ("Cam_PhoneOTS", "Cam_PhoneOTS2", "Cam_ShareOTS"):
        c = bpy.data.objects[cn].data
        c.dof.focus_object = obs[0]; c.dof.aperture_fstop = 5.6
    # desk top height: where Claude stands
    mroot = bpy.data.objects["Mascot_Root"]
    sc.frame_set(1)
    top = mroot.matrix_world.translation.z
    # sticky notes at the desk front (reference: yellow + orange)
    for k, ((x, y), col, rz) in enumerate(STICKIES):
        me = bpy.data.meshes.new(f"Sticky{k}")
        w, d, h = 0.075, 0.075, 0.0015
        vs = [(sx * w, sy * d, sz * h) for sz in (0, 1) for sy in (-1, 1) for sx in (-1, 1)]
        fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        me.from_pydata(vs, [], fs)
        ob = bpy.data.objects.new(f"Sticky{k}", me); sc.collection.objects.link(ob)
        ob.location = (x, y, top + 0.0005); ob.rotation_euler = (0, 0, math.radians(rz))
        mt = bpy.data.materials.new(f"M_Sticky{k}"); mt.use_nodes = True
        bb = mt.node_tree.nodes["Principled BSDF"]; bb.inputs["Base Color"].default_value = (*col, 1.0)
        bb.inputs["Roughness"].default_value = 0.8
        me.materials.append(mt)
    # Codex (the user's own model) on the desk, front-right
    gx = {"__name__": "codex", "__file__": os.path.join(here, "..", "..", "blender", "codex_mascot.py")}
    exec(compile(open(gx["__file__"]).read(), gx["__file__"], "exec"), gx)
    croot, _focus = gx["build_codex"](sc.collection, location=(CODEX_AT[0], CODEX_AT[1], top), rot_z=CODEX_ROT_Z)
    bpy.data.objects["Cam_CodexCU"].data.dof.focus_object = _focus
    # Codex talks like in the earlier reels: a small dry hop as he starts, ">_" brightens with his voice, idle breathing
    xi = [i for i, l in enumerate(LINES) if l["who"] == "X"]
    for f in range(1, sc.frame_end + 1, 2):
        t = (f - 1) / FPS
        hop, sq, glow = 0.0, 0.03 * math.sin(t * 1.9 + 1.3), 1.0
        for i in xi:
            l = LINES[i]; s0 = t - l["t"]
            if 0 <= s0 <= l["d"]:
                env = l["env"][min(len(l["env"]) - 1, int(s0 * FPS))]
                hop = 0.14 * max(0.0, math.sin(math.pi * min(1.0, s0 / 0.30))) if s0 < 0.30 else 0.0
                sq += -0.08 * env; glow = 1.0 + 0.7 * env
        croot["hop"], croot["squash"], croot["glow"], croot["cursor"] = hop, sq, glow, 1.0
        for p in ("hop", "squash", "glow", "cursor"):
            croot.keyframe_insert(f'["{p}"]', frame=f)
    ng = bpy.data.node_groups.new("RefBloom", "CompositorNodeTree")   # lit screens and Codex's ">_" bloom softly
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    gi, go, gl = ng.nodes.new("CompositorNodeRLayers"), ng.nodes.new("NodeGroupOutput"), ng.nodes.new("CompositorNodeGlare")
    gl.inputs["Type"].default_value = "Bloom"; gl.inputs["Threshold"].default_value = 2.6
    gl.inputs["Strength"].default_value = 0.42; gl.inputs["Size"].default_value = 0.40
    ng.links.new(gi.outputs["Image"], gl.inputs["Image"]); ng.links.new(gl.outputs[0], go.inputs[0])
    sc.compositing_node_group = ng; sc.render.use_compositing = True; sc.render.compositor_device = "CPU"
    hd, phn = bpy.data.objects.get("Human_Head"), bpy.data.objects.get("Phone")   # her close-up: focus between face and phone
    sc.frame_set(int(LINES[2]["t"] * FPS) + 5)
    if hd and phn:
        fe = bpy.data.objects.new("CU_Focus", None); sc.collection.objects.link(fe)
        fe.location = hd.matrix_world.translation * 0.45 + phn.matrix_world.translation * 0.55
        c = bpy.data.objects["Cam_Human"].data
        c.dof.focus_object = fe; c.dof.aperture_fstop = 2.8
