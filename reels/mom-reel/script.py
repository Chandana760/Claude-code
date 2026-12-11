"""Daily life: "My mom asked" (desk set, rainy night). Shots follow the reference:
maya  (A: front close-up, phone in her hand, rain window behind)
claude (B: low desk-level close-up, Claude faces camera, her shoulder soft behind)
wide  (C: front, monitor left, mug + paper front-left, Claude right of her hands)
maya2 (D: tighter front close-up, phone put away)
wide2 (end: wide that slowly pulls back, lunch on the desk)
who, text with ElevenLabs v3 tags, shot, acting, start frame of its shot.
Voices: each clip must be placed at its line's start frame (lines.json t = (frame-1)/24 + 0.2), not chained by pauses."""
SCRIPT = [   # (who, text, shot, act, start frame of its shot) -- exact cuts from the reference timeline
  ('M', "[amused, matter-of-fact, quiet] Claude. My mom thinks you're a person.", 'maya', 'flat', 1),   # 0
  ('C', '[pause, curious] ...What did you tell her?', 'claude', 'bounce', 73),   # 1
  ('M', '[flat, casual] That I work with Claude all night.', 'maya', 'flat', 121),   # 2
  ('C', '[thoughtful, dry] That does sound like a person.', 'claude', 'bounce', 169),   # 3
  ('M', "[deadpan, reading] She asked if you've eaten.", 'maya', 'flat', 217),   # 4
  ('C', "[simple, honest] I haven't.", 'claude', 'bounce', 265),   # 5
  ('M', '[deadpan, reading] She asked what your parents do.', 'maya', 'flat', 313),   # 6
  ('C', "[hesitant, slow] ...It's complicated.", 'claude', 'bounce', 361),   # 7
  ('M', "[flat, a little amused] She asked if you're single.", 'wide', 'flat', 409),   # 8
  ('C', '[matter-of-fact] Technically there are millions of me.', 'claude', 'bounce', 457),   # 9
  ('M', "[quick, flat] I'm not telling her that.", 'maya', 'flat', 505),   # 10
  ('C', "[calm, gentle] Tell her I'm a computer program.", 'claude', 'bounce', 553),   # 11
  ('M', '[flat] I did. [softer, quoting her mom] She said, "Still. Is he kind to you?"', 'maya', 'flat', 601),   # 12
  ('C', '[pause, unsure, quiet] ...Am I?', 'claude', 'bounce', 721),   # 13
  ('M', "[dry, teasing] You say I'm absolutely right forty times a day.", 'maya2', 'flat', 751),   # 14
  ('C', "[careful, honest] That's not the same thing.", 'claude', 'bounce', 817),   # 15
  ('M', "[softer] No. ...You asked if I'd slept.", 'maya2', 'flat', 865),   # 16
  ('C', '[curious, hopeful] Had you?', 'claude', 'bounce', 937),   # 17
  ('M', '[flat, deadpan] No.', 'maya2', 'flat', 961),   # 18
  ('C', '[gentle, firm] Tell her I said sleep.', 'wide', 'bounce', 1009),   # 19
  ('M', "[warm, casual] She's sending you food.", 'maya2', 'flat', 1033),   # 20
  ('C', "[simple, gentle] I can't eat.", 'claude', 'squint', 1057),   # 21 -- the only squint (shot 7)
  ('M', '[pleased, little smile] More for me.', 'wide2', 'flat', 1105),   # 22
]
SHOT_FRAMES = [r[4] for r in SCRIPT]   # each line's shot starts on this frame (24 fps, 1176 frames)
CAPTIONS = {}
STABILITY = {}

DESK_LAYOUT = {
  "Monitor":     ((-0.15, 0.12), 68, (1.125, 1.125, 0.95)),   # 68 deg side view; solved: top level with her forehead, ~34% of the screen in Cam_Wide, window gap before her shoulder
  "Keyboard":    ((0.30, -0.06), 0, None),      # dark keyboard in front of her, behind the mug
  "Mug":         ((0.26, -0.245), 180, None),   # white mug centre-front, handle to the left, on the notepad
  "StickyNotes": ((0.23, -0.235), None, None),  # white notepad under the mug, yellow sticky to its right
  "Mascot_Root": ((0.74, -0.18), None, None),   # wides: as far right as stays fully in Cam_Wide (close-ups cheat +0.12, MASCOT_SHOT_POS)   # Claude just right of the mug, in front of her left hand (reference)
  "City_Near_Buildings":    ((0.0, 2.0), None, None),   # near city block pushed back ~2 m: no rooftop "box" behind her head,
  "City_Near_LightsBlue":   ((0.0, 2.0), None, None),   # it blurs into the night skyline instead (reference)
  "City_Near_LightsYellow": ((0.0, 2.0), None, None),
  }
# Standard set look (purple window, lights, monitor, lamp, plant) is kept as is; only rain is added on the glass
RAIN = True
SCREEN = [(0, 0.0, "dash_bars")]       # slate page with thick bright-blue bars and white blocks (reference)
SCREEN_GLOW = 4.0                      # bright screen: pops against the dark window (reference)
RAIN_STRENGTH = 2.2                # subtle streaks: 60% dimmer
RAIN_OPACITY = 0.4                 # and 60% fainter
SKY_STOPS = [(0.0, (0.0060, 0.0042, 0.0200)), (1.0, (0.0200, 0.0110, 0.0480))]   # purple night sky through the glass
LIGHT_SET = {"Key_DeskWarm": (135, None, None)}            # key a little softer...
LIGHT_SIZE = {"Key_DeskWarm": 1.8}                          # ...and a bigger source: warm, soft natural shadows
MASCOT_ROT_Z = -9                  # Claude faces the wide camera
MASCOT_SHOT_ROT = {"claude": -20}   # in his close-up he turns to face that camera (from the front right)
OBJ_COLORS = {"Human_Outfit_TeeCollar": (0.0091, 0.0091, 0.0116)}   # charcoal #18181C inner turtleneck under her chin
PROP_COLORS = {"M_Char_Tee": (0.0091, 0.0091, 0.0116),   # #18181C inner shirt (her lavender jacket keeps its own colour)
               "M_NoteOrange": (1.0, 0.80, 0.12), "M_Paper": (0.92, 0.92, 0.90),   # yellow sticky, white notepad
               "M_Keycaps": (0.06, 0.06, 0.08), "M_KeycapsAccent": (0.10, 0.10, 0.13),   # dark keyboard
               "M_MonitorPlastic": (0.012, 0.012, 0.014)}   # solid dark charcoal monitor casing
DESK_HIDE = ["DeskLamp", "Window_Frame"]   # no lamp; deep box frame replaced by thin glass-wall bars (reference)           # no lamp on the desk (reference)
# Phone in her right hand (screen-left) until the cut to line 14 (reference: she puts it away)
PHONE_TARGET = (0.068, -0.30, 1.03)     # fist on her chest, just left of and behind the phone
PHONE_REACH = 0.82                      # forearm foreshortened so the hand comes in close to her chest
PHONE_OFFSET = (-0.015, -0.075, 0.025)   # phone centred on her chest (x 0.46), top edge just below her chin
PHONE_ROT = (-12, 0, -15)               # 12 deg back, 15 deg turned in toward her face
PHONE_HAND_SCALE = 0.85                 # smaller fist, tucked behind the phone's left side
PHONE_PLAIN = True                   # clean flat back: no camera bump      # phone centred above her fist, hand tucked low behind it (reference)
PHONE_COLOR = (0.0159, 0.0185, 0.0232)   # #22252A dark charcoal
PHONE_SIZE = (0.14, 0.018, 0.25)
PHONE_POS = (0.43, 0.12, 1.03)        # world: in front of her chest/collarbone, top edge just below her chin
PHONE_MATERIAL = (0.3, 0.4)            # metallic, roughness
PHONE_HAND_COLOR = (0.888, 0.479, 0.330)   # #F2B89B small flat-shaded hand on the lower-left edge
HEAD_PHONE_PITCH = 6                   # head tips ~6 deg down at the phone (frames 1-750), level after
HEAD_YAW_PHONE = 8                     # frames 1-750: body is at -2, so the head nets ~6 deg right (toward the phone/Claude)
HEAD_YAW = 8                           # frames 751+: nets ~6 deg right toward Claude, level
TYPING_REACH = 0.62                    # forearms foreshortened: resting hands sit on the desk behind the keyboard
MITTEN_PUSH = 0.03                     # small hands peek out of the cuffs
MITTEN_HANDS = True                    # both hands = the same smooth rounded mitten as on the phone
MOUTH_BOX = True                       # small clean rectangle mouth: thin line closed, little box talking
SET_ENV = {"CLAUDE_STYLE": "star", "CLAUDE_COLOR": "#E86A33", "CLAUDE_FACES": 180, "CLAUDE_WIDTH": 0.23,   # plump 6-lobed star Claude
           "HUMAN_ROT_Z": -2, "MITTEN_SCALE": 0.55, "MITTEN_TUCK": 1}   # shoulders turned 8 deg toward Claude (was -10)   # plumper, rounded 6-lobed Claude (~180 facets)
STATIC_RIG = True                      # head locked straight, Claude grounded and still (no hops)
PUPIL_PHONE_DZ = -0.010                # pupils just below centre: awake, reading the phone
PHONE_GLOW = (0.72, 0.86, 1.0, 0.25)   # #DDEEFF screen glow on her chin and glasses, low power
DESK_EXTEND_LEFT = 0.25            # desk reaches further left (-X) for the monitor
DESK_RAISE = 0.10                  # taller table: desk top at her lower chest (reference)
TYPING = ((-0.03, -0.586, 0.885), (0.0, -0.594, 0.892))   # forearms low and level: both mittens rest on the desk behind the keyboard
PHONE_UNTIL = 14
PHONE_HIDE_SHOTS = []        # Claude close-ups: phone away, her arm resting (reference)
MASCOT_SHOT_POS = {"claude": (0.84, -0.18)}   # close-ups: Claude +0.12 right, clear desk gap after the keyboard (REF 2, 3, 7)   # close-up cheat: Claude just in front of her left shoulder
DESK_EXTEND_FRONT = 0.45           # deeper desk: room in front of Claude for the low close-up
DESK_EXTEND_RIGHT = 0.40           # room right of Claude: no desk end in his low close-up
# Head faces the camera, a touch toward screen-left (her right) like the reference; lower hz = more to screen-left
# Pose B (lines 0-13, phone up): head ~10 deg down to the phone; Pose A (14+): level, eyes slightly down to the desk
HEAD_LINE_ROT = {i: ((0.05 if i < 14 else 0.0), -0.06, (0.16 if i < 14 else 0.12)) for i in range(23)}
for i, hz in ((8, 0.05), (19, 0.12), (22, 0.12)):
    HEAD_LINE_ROT[i] = (HEAD_LINE_ROT[i][0], -0.06, hz)
PUPIL_LINE = {i: ((0.0, -0.13) if i < 14 else (0.06, -0.04)) for i in range(23)}   # B: on the phone, A: slightly down to Claude/desk
DESK_PROPS = {
  "DeskFront": ("panel", (0.075, -0.795, 0.396, 2.35, 0.792), 0),  # closed desk front: no legs or chair under it (reference)
  "BookStack": ("books", (0.98, -0.08, 0.85, [(0.10, 0.09, 0.26), (0.80, 0.13, 0.08)]), -8),   # far right: dark blue-purple book under a coral-red one
  "GlassBars": ("glasswall", (0.0, 1.30, 0.0, (-1.05, -0.20, 0.85, 1.70), (1.95,), (-1.1, 1.1), (0.95, 2.75), 0.95), 0),   # thin black mullions
  "CityBokeh": ("bokeh", (0.0, 2.6, 0.0, 14, (-1.4, 2.0), (0.9, 2.5), [(1.0, 0.42, 0.054), (0.198, 0.138, 0.855)], 2.5), 0),   # #FFAE42 amber + #7B68EE lavender windows
}
SHOT_HIDE = {"Monitor": ["maya", "maya2"], "Mug": ["claude"], "BookStack": ["claude"]}       # clean background in her close-ups (reference)
# Cameras (1080x1920, 24 fps, f/2.2). Pipeline name -> shot name:
#   Cam_Human = Cam_Maya_Phone (REF 1), Cam_Mascot = Cam_Claude (REF 2), Cam_Wide = Cam_Wide (REF 3, 5),
#   Cam_Human2 = Cam_Maya_Close (REF 4), Cam_Wide2 = Cam_End_Pullback (REF 6)
CAMS = {
  "Cam_Wide":   ((0.42, -2.15, 1.27), (0.42, 0.30, 1.05), 44, 2.2),   # medium-wide ~40mm, her centre-right, window headroom
  "Cam_Human":  ((0.42, -0.66, 1.30), (0.40, 0.30, 1.24), 31, 2.2),   # tight chest-up, face + raised phone
  "Cam_Mascot": ((0.60, -0.84, 0.975), (0.80, -0.18, 0.985), 36, 2.2),   # +0.12 with Claude   # moved +0.08 with Claude: same framing   # low, a little left: keyboard edge mid-left  # Claude lower-right; her shoulder/torso upper-left, face out of frame
}
EXTRA_CAMS = {                      # (loc, target, lens, fstop, focus distance)
  "Cam_Human2": ((0.39, -0.65, 1.36), (0.39, 0.30, 1.33), 36, 2.2, 0.97),   # same framing as Cam_Maya_Phone
  "Cam_Wide2":  ((0.42, -2.15, 1.27), (0.42, 0.30, 1.05), 44, 2.2, 2.38),   # end: starts on the Cam_Wide framing
}
SHOT_XFORM = {"claude": {"StickyNotes": ((0.61, -0.50), None, 0.25), "Keyboard": ((0.44, -0.12), None, None)}}   # close-up: note edge in the bottom-left (reference)
CAM_PATH = {22: (36, (0.42, -2.25, 1.29), (0.42, 0.30, 1.07), 35)}   # ~20% wider, stays close   # last 36 frames: pull back to ~30mm, more desk + window
SMILE_LINES = [22]                  # "More for me." with a smile
BLINK_EVERY = 70                    # Maya blinks about every 70 frames
SQUINT_X = 1.2                      # shot 7 squint: each eye bar 1.2x wider
SQUINT_Z = 0.45                     # shot 7 squint: eyes scale to 0.45 in Z
CAM_RENAME = {"Cam_Human": "Cam_Maya_Phone", "Cam_Mascot": "Cam_Claude",
              "Cam_Human2": "Cam_Maya_Close", "Cam_Wide2": "Cam_End_Pullback"}   # Cam_Wide keeps its name
