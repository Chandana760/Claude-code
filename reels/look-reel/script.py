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
  ('C', "It's connected to your lead tracker.", 'phone', 'bounce', 0),          # 13 Live (same continuous shot)
  ('M', "Wait, now it's a chart.", 'phone', 'surprised', 0),                    # 14 it turns into a chart
  ('C', "You got numbers. Numbers get a chart.", 'claude', 'bounce', 0),        # 15
  ('C', "What did you even use?", 'claude', 'flat', 0),                         # 16 Claude (user's script), read with the reference's delivery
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
  "Mascot_Root": ((0.31, -0.22), None, None),
  "Plant":       ((-0.06, -0.20), 0, None),   # plant at the far left of the desk (seen in the end slide, reference)   # forward on the desk like the reference, well clear of the edge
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
             "Key_MayaWarm": (70,  (-0.45, -1.3, 1.75), (0.45, 0.25, 1.25)),   # warm sunset key on her face (reference)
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
PHONE_GLOW = (1.0, 0.74, 0.58, 11.0)   # pale screen glow on her face from below (reference: near-white, slightly warm)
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
_POVCAM = ((0.36, 0.32, 0.978), (0.40, -0.10, 0.838))
CAMS = {
  "Cam_Wide":   ((0.50, -2.80, 1.32), (0.60, 0.30, 1.05), 51, 2.2),          # REF wide: her centre-left, Claude front-left, Codex front-right
  "Cam_Human":  ((0.46, -1.05, 1.30), (0.45, 0.50, 1.39), 46, 2.2),          # REF her close-up: face centre, phone at her chest
  "Cam_Mascot": ((0.30, -1.10, 0.87), (0.20, -0.40, 0.97), 44, 2.2),         # REF Claude close-up at desk level, her soft behind at the right
  # REF Codex close-up: low at his eye line from the front-right, so her body (not the monitor) fills the soft
  # background behind him, the pink mug at the left edge, an orange sticky in front
  "codex":   ("Cam_CodexCU", (1.455, -1.265, 0.883), (0.93, -0.32, 0.875), 72, 2.0, (0.90, -0.30, 0.86)),
  "phone":   ("Cam_PhoneOTS", *_POVCAM, 30, 2.8, (0.33, 0.035, 0.846)),   # her view: one continuous shot, starts close, eases back
  "phonein": ("Cam_PhoneIns", *_POVCAM, 30, 2.8, (0.33, 0.035, 0.846)),   # her view again after "Glance." (reference)
  "share":   ("Cam_ShareOTS", *_POVCAM, 30, 2.8, (0.33, 0.035, 0.846)),   # her view: the Glance page, pushes in hard
}
SHOT_CAM_NAMES = {"wide": "Cam_Wide", "maya": "Cam_Human", "claude": "Cam_Mascot"}
# --- cuts and timing: from the voice timeline (lines.json) so they follow the takes
import json as _json, os as _os
_LJ = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "lines.json")
_L = _json.load(open(_LJ))["lines"] if _os.path.exists(_LJ) else None
_LEAD = 0.2                                  # animate.py CUT_LEAD
# reference: cut to her phone just after "Where's that?" -- the widget pops in on screen before she reacts
CUT_EARLY = {11: round(_L[11]["t"] - _LEAD - (_L[10]["t"] + _L[10]["d"] + 0.25), 2)} if _L else {}
# reference: after "Glance." a short look at the phone before the wide
INSERT_SHOTS = {18: ("phonein", round((_L[18]["t"] - _LEAD) - (_L[17]["t"] + _L[17]["d"] + 0.30), 2))} if _L else {}
_SHOTS = [l[2] for l in SCRIPT]
_SEGS = []
for _i, _sh in enumerate(_SHOTS):            # segment list exactly as animate.py builds it (insert before its line)
    if _i in INSERT_SHOTS:
        _SEGS.append(INSERT_SHOTS[_i][0])
    _SEGS.append(_sh)
# Slow push-in on every shot like the reference. Her phone view: ONE continuous shot that starts close on the tilted
# phone and eases back (reference 20.1-31.7 s); the Glance page pushes in hard
_LENS = {"wide": (51, 56), "maya": (46, 49), "claude": (44, 50), "codex": (72, 78), "phonein": (40, 37), "share": (30, 52)}
_PHONE_LENS = [(53, 49), (49, 45), (45, 40), (40, 35)]
_pk = iter(_PHONE_LENS)
CAM_MOVES = [(k, sh, *(next(_pk) if sh == "phone" else _LENS[sh])) for k, sh in enumerate(_SEGS) if sh in _LENS or sh == "phone"]
# end: the camera slides left past Claude (he drifts right in frame, the plant comes in at the left) -- reference
CAM_PATH = {len(_SEGS) - 1: (90, (0.21, -1.13, 0.87), (0.13, -0.40, 0.96), 47)}
_POV_SET = {"Monitor": ((0.66, -0.52), 162, (1.0, 1.0, 1.0)), "Keyboard": ((0.25, -0.30), -30, (1.0, 1.0, 0.5))}
_POV = ["phone", "phonein", "share"]
SHOT_XFORM = {sh: _POV_SET for sh in _POV}
_HEAD = ["Human_Head", "Human_HeadMesh", "Human_Hair", "Human_Glasses", "Human_Lashes", "Human_Eyebrows", "Human_Eyelids",
         "Human_Pupils", "Human_EyeWhites", "Human_Mouth", "Human_Blush", "Human_Neck"]
SHOT_HIDE = {"Mug": ["claude"] + _POV, "Monitor": ["maya"], "Mascot_Root": _POV, **{n: _POV for n in _HEAD}}
EXPOSURE = -0.40
POV_CAMS = ("Cam_PhoneOTS", "Cam_PhoneIns", "Cam_ShareOTS")
POV_DOLLY = ("Cam_PhoneOTS", 0.05, 0.0) 
PHONE_LENS_PATH = (47, 35)                   # lens over the whole phone shot: close on the phone -> eased back (reference)     # across the whole phone shot: eases back 5 cm and rolls 4 deg (reference)
CODEX_AT = (0.90, -0.30)     # Codex front-right on the desk, in front of the monitor (reference wide)
CODEX_ROT_Z = -12            # turned a little toward the wide camera
CODEX_CU_ROT = 31            # close-up: square to its camera (reference)
BALL = ((0.00, -0.44), 0.055, (1.0, 0.36, 0.08))   # small orange ball at the far left, seen as the end shot slides (reference)
MUG_COLOR = (0.95, 0.52, 0.62)   # light pink mug (reference)
STICKIES = [((0.47, -0.55), (1.0, 0.82, 0.16), -6), ((0.93, -0.58), (1.0, 0.48, 0.14), 5)]   # yellow + orange notes at the desk front
PHONE_STATES = [(11, 1.40, "widget"), (13, 0.10, "live"), (13, -0.60, "live4"), (13, -1.20, "live5"), (14, 0.80, "chart"), (20, 0.50, "share")]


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
    pov.keyframe(bpy, obs, pov_cams=POV_CAMS, also_hide=())
    for cn in POV_CAMS:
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
    # Codex talks visibly (user: "movement of codex"): a hop as he starts, a little bounce + squash on every syllable,
    # a side-to-side sway while he speaks; gentle breathing when he is quiet (same feel as Claude's talking)
    for f in range(1, sc.frame_end + 1):
        t = (f - 1) / FPS
        hop, sq, tilt, glow = 0.0, 0.04 * math.sin(t * 2.1 + 1.3), 0.0, 1.0
        for i in xi:
            l = LINES[i]; s0 = t - l["t"]
            if -0.15 <= s0 <= l["d"] + 0.25:
                k = min(len(l["env"]) - 1, max(0, int(s0 * FPS)))
                env = l["env"][k] if 0 <= s0 <= l["d"] else 0.0
                start = max(0.0, math.sin(math.pi * (s0 + 0.15) / 0.45)) if s0 < 0.30 else 0.0   # hop up as he starts
                hop = 0.12 * start + 0.06 * env   # small lift only (user: Codex jumped too much; reference barely bobs)
                sq = -0.10 * start + 0.12 * env - 0.06 * max(0.0, 1 - abs(s0 - l["d"] - 0.1) / 0.15)   # tiny squash only: his shape stays true (user: Codex looked stretched)
                tilt = 0.10 * math.sin(s0 * 7.0) * min(1.0, env * 2)
                glow = 1.0 + 0.8 * env
        croot["hop"], croot["squash"], croot["tilt"], croot["glow"], croot["cursor"] = hop, sq, tilt, glow, 1.0
        for p in ("hop", "squash", "tilt", "glow", "cursor"):
            croot.keyframe_insert(f'["{p}"]', frame=f)
    from mathutils import Quaternion, Vector
    marks = sorted((m.frame, m.camera.name if m.camera else "") for m in sc.timeline_markers)
    # Codex turns square to his own close-up camera only in that shot (reference); otherwise toward the wide camera
    for f, cn in marks:
        croot.rotation_euler.z = math.radians(CODEX_CU_ROT if cn == "Cam_CodexCU" else CODEX_ROT_Z)
        croot.keyframe_insert("rotation_euler", index=2, frame=f)
    # her hands in the phone POV shots: a soft warm fill from behind the camera, on only in those shots
    # (user: "why her hands are black" - after the face light was softened the fists went dark)
    ld = bpy.data.lights.new("POV_HandFill", "AREA"); ld.energy = 14.0; ld.size = 0.5; ld.color = (1.0, 0.80, 0.66)
    hf = bpy.data.objects.new("POV_HandFill", ld); sc.collection.objects.link(hf)
    cp = Vector(_POVCAM[0]); hf.location = cp + Vector((0.0, -0.10, 0.14))
    hf.rotation_euler = (Vector(_POVCAM[1]) - hf.location).to_track_quat('-Z', 'Y').to_euler()
    for f, cn in marks:
        hf.hide_render = cn not in POV_CAMS
        hf.keyframe_insert("hide_render", frame=f)
    # orange ball at the far left of the desk (reference end shot)
    (bx, by), br, bc = BALL
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=br, location=(bx, by, top + br))
    ball = bpy.context.active_object; ball.name = "Ball_Orange"
    bm_ = bpy.data.materials.new("M_BallOrange"); bm_.use_nodes = True
    bm_.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*bc, 1.0)
    bm_.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.7
    ball.data.materials.append(bm_)
    # her phone view: one continuous shot that eases back and rolls a little across all its lines (reference)
    cn, back, roll = POV_DOLLY
    cam = bpy.data.objects[cn]
    fr = [f for f, c in marks if c == cn]
    if fr:
        f0 = fr[0]
        nxt = [f for f, c in marks if f > fr[-1]]
        f1 = (nxt[0] - 1) if nxt else sc.frame_end
        loc0, rot0 = cam.location.copy(), cam.rotation_euler.copy()
        cam.keyframe_insert("location", frame=f0); cam.keyframe_insert("rotation_euler", frame=f0)
        axis = rot0.to_matrix() @ Vector((0, 0, 1))              # camera's backward axis
        cam.location = loc0 + axis * back
        cam.rotation_euler = (rot0.to_quaternion() @ Quaternion((0, 0, 1), math.radians(roll))).to_euler()
        cam.keyframe_insert("location", frame=f1); cam.keyframe_insert("rotation_euler", frame=f1)
        cam.location, cam.rotation_euler = loc0, rot0
    def _fcurves(idb):
        out = []
        for ad in (idb.animation_data,):
            if ad and ad.action:
                out += list(getattr(ad.action, "fcurves", []) or [])
                for layer in getattr(ad.action, "layers", []):
                    for strip in layer.strips:
                        for cb in getattr(strip, "channelbags", []):
                            out += list(cb.fcurves)
        return out
    for idb in (cam,):                                           # the phone shot eases: smooth start and settle (lens stays linear)
        for fc in _fcurves(idb):
            if fc.data_path in ("location", "rotation_euler", "lens"):
                for kp in fc.keyframe_points:
                    if kp.interpolation != "CONSTANT":
                        kp.interpolation = "SINE"; kp.easing = "EASE_IN_OUT"
    if fr:                                                       # phone lens: ONE ease-back over the whole shot (no
        ad = cam.data.animation_data                             # per-line keys pulling it back and forth)
        if ad and ad.action:                                     # (object + lens share one slotted action: drop the lens curve)
            for layer in ad.action.layers:
                for st in layer.strips:
                    for cb in st.channelbags:
                        for fc in [fc for fc in cb.fcurves if fc.data_path == "lens"]:
                            cb.fcurves.remove(fc)
        cam.data.lens = PHONE_LENS_PATH[0]; cam.data.keyframe_insert("lens", frame=f0)
        cam.data.lens = PHONE_LENS_PATH[1]; cam.data.keyframe_insert("lens", frame=f1)
        for fc in _fcurves(cam.data):
            for kp in fc.keyframe_points:
                kp.interpolation = "SINE"; kp.easing = "EASE_IN_OUT"
    for fc in _fcurves(croot):                                   # Codex's turn switches on the cut (no slide)
        if fc.data_path == "rotation_euler":
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    for fc in _fcurves(bpy.data.objects["Cam_ShareOTS"].data):    # the Glance page: push-in speeds up (reference)
        if fc.data_path == "lens":
            for kp in fc.keyframe_points:
                kp.interpolation = "QUAD"; kp.easing = "EASE_IN"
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
