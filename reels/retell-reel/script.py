"""Retell AI reel ("Voice agent in three minutes"). Same desk set as the designer reel, laid out like the reference:
Claude front-left on the desk, mug centre, keyboard, monitor on the right facing her; she holds her phone the whole time;
sunset city window (purple sky, orange horizon).
Shots (reference order): wide, claude, phone (over-the-shoulder phone: Recents), maya, claude, maya, claude,
screen (Retell agent page), call (phone call screen, push-in), maya x3, call, maya, screen2 (calendar), maya, claude, end (pull-back)."""
SCRIPT = [   # (who, text, shot, act, unused): the user's script (Dec 17); timing comes from the voice takes (voices.py)
  ('M', "Claude, I'm so tired.", 'wide', 'flat', 0),
  ('C', 'What happened?', 'claude', 'bounce', 0),
  ('M', "I've called this voice agent a hundred times. Change the prompt, make another call, tweak it again,", 'phone', 'flat', 0),
  ('M', "and it's still not right.", 'maya', 'flat', 0),
  ('C', 'How many clients need one?', 'claude', 'bounce', 0),
  ('M', 'Five, by next Friday.', 'maya', 'worried', 0),
  ('C', "Alright. Send me the dentist's website.", 'claude', 'bounce', 0),
  ('C', 'Done. Give it a call.', 'screen', 'bounce', 0),
  ('A', 'Thanks for calling Bright Smile Dental. How can I help you?', 'call', 'flat', 0),
  ('M', 'Are you open on Saturdays?', 'maya', 'flat', 0),
  ('A', "Yes, we're open from nine to one. Would you like me to book you in?", 'maya', 'flat', 0),
  ('M', 'Sure.', 'maya', 'flat', 0),
  ('A', "There's a ten o'clock slot. Should I book it?", 'slot', 'flat', 0),      # NEW shot: calendar, Sat 10:00 offered
  ('M', 'Yes.', 'yes', 'flat', 0),                                             # NEW shot: her view of the call, she answers
  ('A', "You're booked for Saturday at ten.", 'screen2', 'flat', 0),
  ('M', 'That took three minutes. What is this?', 'maya', 'surprised', 0),
  ('C', 'Retell AI lets AI voice agents listen, think, and speak on every call.', 'claude', 'bounce', 0),
  ('C', 'And the first one took…', 'claude', 'bounce', 0),
  ('M', "Let's not talk about the first one.", 'end', 'flat', 0),
]
DESK_LAYOUT = {   # solved from the reference wide (shot 9) through Cam_Wide: each prop sits where the video has it
  "Monitor":     ((1.08, -0.06), -66, (1.22, 1.22, 1.22)),   # reference wide: standing on the desk right beside her, turned in toward her, base flat on the desk
  "Keyboard":    ((0.58, 0.04), -8, 1.25),   # dark keyboard across her front, behind the mug
  "Mug":         ((0.62, -0.24), 180, (1.69, 1.69, 1.35)),   # white mug centre-front on the notepad, handle to the left (user spec)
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
SKY_STOPS = [(0.0, (0.95, 0.40, 0.10)), (0.63, (0.98, 0.45, 0.14)), (0.68, (0.85, 0.28, 0.34)), (0.74, (0.36, 0.10, 0.40)), (1.0, (0.10, 0.04, 0.24))]   # sunset: orange horizon -> magenta -> purple (reference)   # purple night sky through the glass (user's purple)
LIGHT_SET = {"Key_DeskWarm": (60, (1.15, -1.7, 2.2), (0.45, 0.25, 1.25)),
             "Key_MayaWarm": (190, (-0.45, -1.3, 1.75), (0.45, 0.25, 1.25)),   # warm sunset key on her face (reference)
             "Practical_DeskLamp": (0, None, None),                         # small lamp glowing behind the monitor (reference)
             "Rim_MascotWarm": (45, None, None),
             "Rim_WindowPurple": (70, None, None)}
LIGHT_COLORS = {"Key_DeskWarm": (1.0, 0.66, 0.40), "Key_MayaWarm": (1.0, 0.45, 0.20)}   # warm orange sunset light (reference)
LIGHT_SIZE = {"Key_DeskWarm": 2.2, "Key_MayaWarm": 1.6}    # big soft sources: soft natural shadows
MASCOT_ROT_Z = 30                   # Claude faces the wide camera
MASCOT_SHOT_ROT = {"claude": 22}   # turned to his right like the reference
MASCOT_SHOT_POS = {"claude": (0.20, -0.40)}   # close-up: Claude cheated forward on the desk, her soft behind at the right (reference)   # close-up: Claude square to the camera (reference)
PROP_COLORS = {"M_Char_Outfit": (0.13, 0.085, 0.36), "M_Char_Tee": (0.040, 0.036, 0.020),   # pink-lilac jacket (image 235) + dark olive top
               "M_NoteOrange": (1.0, 0.80, 0.12), "M_Paper": (0.92, 0.92, 0.90),   # yellow sticky, white notepad
               "M_Keycaps": (0.028, 0.028, 0.045), "M_KeycapsAccent": (0.05, 0.05, 0.08),   # dark navy keyboard (reference)
               "M_WarmWood": (0.16, 0.115, 0.105), "M_WarmWoodDark": (0.075, 0.055, 0.05), "M_DeskFront": (0.045, 0.032, 0.028),   # grey-brown desk like the reference (sampled), not orange wood
               "M_MonitorPlastic": (0.004, 0.004, 0.005)}   # solid dark charcoal monitor casing
DESK_HIDE = ["Window_Frame", "DeskLamp"]   # no lamp; deep box frame replaced by thin glass-wall bars (reference)           # no lamp on the desk (reference)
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
PHONE_GLOW = (1.0, 0.50, 0.25, 22.0)   # warm screen glow lighting her face from below (reference)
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
HEAD_LINE_ROT = {i: (0.0, -0.06, 0.12) for i in range(19)}     # facing the camera (reference)
PUPIL_LINE = {i: (-0.04, -0.02) for i in range(19)}            # eyes a touch toward Claude (screen left)
DESK_PROPS = {
  "DeskFront": ("panel", (0.075, -0.665, 0.34, 2.35, 0.68), 0),  # closed desk front: no legs or chair under it (reference)
  "BookStack": ("books", (1.40, 0.00, 0.85, [(0.05, 0.12, 0.45), (0.90, 0.62, 0.05), (0.90, 0.30, 0.05)]), -8),   # far right, beside/behind the monitor: blue, yellow, orange (user spec)
  "GlassBars": ("glasswall", (0.0, 1.30, 0.0, (-1.05, -0.20, 0.85, 1.70), (1.95,), (-1.1, 1.1), (0.95, 2.75), 0.95), 0),   # thin black mullions
  "CityBokeh": ("bokeh", (0.0, 2.6, 0.0, 14, (-1.4, 2.0), (0.9, 2.5), [(1.0, 0.42, 0.054), (0.198, 0.138, 0.855)], 2.5), 0),   # #FFAE42 amber + #7B68EE lavender windows
}
# Cameras (1080x1920, 24 fps). Standard desk cameras (4-tuples) + this episode's own angles (6-tuples)
CAMS = {
  "Cam_Wide":   ((0.50, -2.80, 1.32), (0.72, 0.30, 1.05), 51, 2.2),          # REF wide: her left of centre, Claude front-left, monitor right
  "Cam_Human":  ((0.46, -1.05, 1.30), (0.45, 0.50, 1.36), 46, 2.2),          # REF her close-up: face centre, phone at her chest
  "Cam_Mascot": ((0.30, -1.10, 0.87), (0.20, -0.40, 0.97), 44, 2.2),         # REF Claude close-up at desk level, her soft behind at the right (face cut by the edge)
  "phone":   ("Cam_PhoneOTS", (0.36, 0.32, 0.978), (0.40, -0.10, 0.838), 30, 2.8, (0.33, 0.035, 0.846)),   # her view of the phone, monitor behind (reference)
  "call":    ("Cam_CallOTS", (0.36, 0.32, 0.978), (0.40, -0.10, 0.838), 30, 2.8, (0.33, 0.035, 0.846)),   # her view of the phone, monitor behind (reference)
  "screen":  ("Cam_ScreenCU", (0.53, -0.55, 1.30), (0.951, 0.113, 1.12), 24, 4.0, (0.967, 0.102, 1.185)),   # REF monitor close-up
  "slot":    ("Cam_ScreenCU3", (0.53, -0.55, 1.30), (0.951, 0.113, 1.12), 24, 4.0, (0.967, 0.102, 1.185)),   # NEW: calendar, Sat 10:00 offered (push-in)
  "yes":     ("Cam_YesOTS", (0.36, 0.32, 0.978), (0.40, -0.10, 0.838), 30, 2.8, (0.33, 0.035, 0.846)),   # NEW: her view of the call as she says yes (tight)
  "screen2": ("Cam_ScreenCU2", (0.53, -0.55, 1.30), (0.951, 0.113, 1.12), 24, 4.0, (0.967, 0.102, 1.185)),
  "end":     ("Cam_EndWide", (0.50, -2.80, 1.32), (0.72, 0.30, 1.05), 51, 2.2, (0.45, 0.40, 1.30)),
}
SHOT_CAM_NAMES = {"wide": "Cam_Wide", "maya": "Cam_Human", "claude": "Cam_Mascot"}
# Push-ins on EVERY shot like the reference (it zooms slowly into each shot; the call pushes in hard on the phone).
# (line, cam, lens from, lens to). The last shot pulls back (CAM_PATH).
_W, _H, _C, _S = (51, 56), (46, 50), (44, 50), (24, 27)
CAM_MOVES = [(0, "wide", *_W), (1, "claude", *_C), (2, "phone", 34, 60), (3, "maya", *_H), (4, "claude", *_C),
             (5, "maya", *_H), (6, "claude", *_C), (7, "screen", *_S), (8, "call", 41, 72), (9, "maya", *_H),
             (10, "maya", *_H), (11, "maya", *_H), (12, "slot", *_S), (13, "yes", 37, 44), (14, "screen2", *_S),
             (15, "maya", *_H), (16, "claude", *_C), (17, "claude", *_C)]
CUT_EARLY = {8: 2.0}   # reference: cut to her phone right after "Done. Give it a call." -- it rings on screen before the agent answers
CAM_PATH = {18: (60, (0.50, -3.40, 1.40), (0.72, 0.30, 1.05), 47)}              # end: pulls back to a wider frame (reference)
# Her view of the phone: the monitor sits behind the phone (reference), her own head is out of the way, Claude out of view
_SCREEN_SET = {"Keyboard": ((0.800, -0.137), 55, None), "BookStack": ((1.16, -0.05), -35, None)}   # keyboard centred below, books right of the stand (reference)
_POV_SET = {"Monitor": ((0.66, -0.52), 162, (1.0, 1.0, 1.0)), "Keyboard": ((0.25, -0.30), -30, (1.0, 1.0, 0.5))}   # monitor top-left, keyboard right of the phone (reference POV)   # monitor top-left, keyboard right (reference POV)
SHOT_XFORM = {"phone": _POV_SET, "call": _POV_SET, "yes": _POV_SET,
}
_HEAD = ["Human_Head", "Human_HeadMesh", "Human_Hair", "Human_Glasses", "Human_Lashes", "Human_Eyebrows", "Human_Eyelids",
         "Human_Pupils", "Human_EyeWhites", "Human_Mouth", "Human_Blush", "Human_Neck"]
SHOT_HIDE = {"Mug": ["claude", "phone", "call", "yes"], "Monitor": ["maya"], "Mascot_Root": ["phone", "call", "yes"], **{n: ["phone", "call", "yes"] for n in _HEAD}}
EXPOSURE = -0.40
POV_CAM_ROLL = {"Cam_PhoneOTS": 5.0, "Cam_CallOTS": -8.0, "Cam_YesOTS": -4.0}   # roll (deg) across each her-view shot


def POST_BUILD(bpy, LINES, FPS, CUT_LEAD):
    import os, sys
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    ph = bpy.data.objects.get("Phone")               # her phone: matte flat slab like the reference (no gloss streak)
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
    mp = bpy.data.materials.get("M_MonitorPlastic")   # matte black monitor: no warm desk reflection turning it brown (reference)
    if mp and mp.node_tree.nodes.get("Principled BSDF"):
        _b = mp.node_tree.nodes["Principled BSDF"]
        _b.inputs["Specular IOR Level"].default_value = 0.03; _b.inputs["Roughness"].default_value = 1.0
    import ref_phone                                 # the exact phone in the reference girl's hand: sharp matte plum slab
    ref_phone.restyle(bpy, PHONE_SIZE)
    import screens
    screens.install(bpy, LINES, FPS, here, bpy.context.scene.frame_end)
    import pov                                       # her view of the phone: phone in her hand, thumb on the screen (reference)
    obs = pov.build(bpy, "Cam_PhoneOTS")
    pov.keyframe(bpy, obs)
    # her-view camera effects like the reference: during each push-in the camera also rolls a little, so the phone
    # turns in frame (reference: the call shot tilts as it pushes in)
    import math
    from mathutils import Quaternion
    sc = bpy.context.scene
    marks = sorted((m.frame, m.camera.name if m.camera else "") for m in sc.timeline_markers)
    for k, (f0, cn) in enumerate(marks):
        deg = POV_CAM_ROLL.get(cn)
        if deg is None:
            continue
        f1 = marks[k + 1][0] - 1 if k + 1 < len(marks) else sc.frame_end
        cam = bpy.data.objects[cn]
        base = cam.rotation_euler.copy()
        cam.keyframe_insert("rotation_euler", frame=f0)
        cam.rotation_euler = (base.to_quaternion() @ Quaternion((0, 0, 1), math.radians(deg))).to_euler()
        cam.keyframe_insert("rotation_euler", frame=f1)
        cam.rotation_euler = base
    # reference zoom curves (measured frame by frame): Recents phone 42% -> 78% of the frame width, steady (~1.8x);
    # the call phone 54% -> 89%, starting slow and speeding up (~1.65x), so its push and turn ease in
    for cn in ("Cam_CallOTS",):
        o = bpy.data.objects[cn]
        for ad in (o.animation_data, o.data.animation_data):
            acts = [ad.action] if ad and ad.action else []
            for act in acts:
                fcs = list(getattr(act, "fcurves", []) or [])
                for layer in getattr(act, "layers", []):
                    for strip in layer.strips:
                        for cb in getattr(strip, "channelbags", []):
                            fcs += list(cb.fcurves)
                for fc in fcs:
                    if fc.data_path in ("lens", "rotation_euler"):
                        for kp in fc.keyframe_points:
                            if kp.interpolation != "CONSTANT":
                                kp.interpolation = "QUAD"; kp.easing = "EASE_IN"
    import screenset                                 # monitor close-ups: clean straight-on set measured from the reference
    screenset.build(bpy)
    sc = bpy.context.scene                           # her close-up: focus between her face and the phone so the
    sc.frame_set(264)                                # phone's edges are crisp like the reference (her face stays sharp)
    hd, phn = bpy.data.objects.get("Human_Head"), bpy.data.objects.get("Phone")
    if hd and phn:
        fe = bpy.data.objects.new("CU_Focus", None); sc.collection.objects.link(fe)
        fe.location = hd.matrix_world.translation * 0.45 + phn.matrix_world.translation * 0.55
        c = bpy.data.objects["Cam_Human"].data
        c.dof.focus_object = fe; c.dof.aperture_fstop = 2.8
    ng = bpy.data.node_groups.new("RefBloom", "CompositorNodeTree")   # lit screens bloom softly (reference phone glare)
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    gi, go, gl = ng.nodes.new("CompositorNodeRLayers"), ng.nodes.new("NodeGroupOutput"), ng.nodes.new("CompositorNodeGlare")
    gl.inputs["Type"].default_value = "Bloom"; gl.inputs["Threshold"].default_value = 2.6
    gl.inputs["Strength"].default_value = 0.42; gl.inputs["Size"].default_value = 0.40
    ng.links.new(gi.outputs["Image"], gl.inputs["Image"]); ng.links.new(gl.outputs[0], go.inputs[0])
    sc.compositing_node_group = ng; sc.render.use_compositing = True; sc.render.compositor_device = "CPU"
    for cn in ("Cam_PhoneOTS", "Cam_CallOTS", "Cam_YesOTS"):
        c = bpy.data.objects[cn].data
        c.dof.focus_object = obs[0]; c.dof.aperture_fstop = 5.6   # monitor behind stays readable (reference)
    # import mascot_star                               # (the user's boxy Claude stays as is: no mesh swap)
    # mascot_star.phone_hand(bpy)                      # rounded mitten holding the phone's lower-left edge
    for ob in [o for o in bpy.data.objects if o.name.startswith("Screen_Code_")]:
        bpy.data.objects.remove(ob, do_unlink=True)   # removed, so no per-shot hide can bring them back
