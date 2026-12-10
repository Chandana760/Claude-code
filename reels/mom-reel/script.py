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
  ('C', "[hesitant, slow] ...It's complicated.", 'claude', 'squint', 361),   # 7
  ('M', "[flat, a little amused] She asked if you're single.", 'wide', 'flat', 409),   # 8
  ('C', '[matter-of-fact] Technically there are millions of me.', 'claude', 'bounce', 457),   # 9
  ('M', "[quick, flat] I'm not telling her that.", 'maya', 'flat', 505),   # 10
  ('C', "[calm, gentle] Tell her I'm a computer program.", 'claude', 'bounce', 553),   # 11
  ('M', '[flat] I did. [softer, quoting her mom] She said, "Still. Is he kind to you?"', 'maya', 'flat', 601),   # 12
  ('C', '[pause, unsure, quiet] ...Am I?', 'claude', 'squint', 721),   # 13
  ('M', "[dry, teasing] You say I'm absolutely right forty times a day.", 'maya2', 'flat', 751),   # 14
  ('C', "[careful, honest] That's not the same thing.", 'claude', 'bounce', 817),   # 15
  ('M', "[softer] No. ...You asked if I'd slept.", 'maya2', 'flat', 865),   # 16
  ('C', '[curious, hopeful] Had you?', 'claude', 'bounce', 937),   # 17
  ('M', '[flat, deadpan] No.', 'maya2', 'flat', 961),   # 18
  ('C', '[gentle, firm] Tell her I said sleep.', 'wide', 'bounce', 1009),   # 19
  ('M', "[warm, casual] She's sending you food.", 'maya2', 'flat', 1033),   # 20
  ('C', "[simple, gentle] I can't eat.", 'claude', 'bounce', 1057),   # 21
  ('M', '[pleased, little smile] More for me.', 'wide2', 'flat', 1105),   # 22
]
SHOT_FRAMES = [r[4] for r in SCRIPT]   # each line's shot starts on this frame (24 fps, 1176 frames)
CAPTIONS = {}
STABILITY = {}

DESK_LAYOUT = {
  "Monitor":     ((-0.15, 0.12), 25, 0.80),     # close at her right side, turned ~25 deg toward her: full screen visible (reference wide)
  "Keyboard":    ((0.30, -0.06), 0, None),      # dark keyboard in front of her, behind the mug
  "Mug":         ((0.26, -0.245), 180, None),   # white mug centre-front, handle to the left, on the notepad
  "StickyNotes": ((0.23, -0.235), None, None),  # white notepad under the mug, yellow sticky to its right
  "Mascot_Root": ((0.56, -0.23), None, None),   # Claude just right of the mug, in front of her left hand (reference)
  }
# Standard set look (purple window, lights, monitor, lamp, plant) is kept as is; only rain is added on the glass
RAIN = True
SCREEN = [(0, 0.0, "dash")]       # slate page with thick bright-blue bars and white blocks (reference)
SCREEN_GLOW = 2.5
RAIN_STRENGTH = 2.2                # subtle streaks: 60% dimmer
RAIN_OPACITY = 0.4                 # and 60% fainter
SKY_STOPS = [(0.0, (0.0041, 0.0065, 0.0103)), (1.0, (0.0041, 0.0065, 0.0103))]   # deep midnight blue-grey #0D131A
LIGHT_COLORS = {"Rim_WindowPurple": (0.42, 0.52, 0.72)}    # cool window light to match the night sky
LIGHT_SET = {"Key_DeskWarm": (135, None, None)}            # key a little softer...
LIGHT_SIZE = {"Key_DeskWarm": 1.8}                          # ...and a bigger source: warm, soft natural shadows
MASCOT_ROT_Z = -4                  # Claude faces the camera
MASCOT_SHOT_ROT = {"claude": 2}   # in his close-up he turns to face that camera (from the front right)
PROP_COLORS = {"M_NoteOrange": (1.0, 0.80, 0.12), "M_Paper": (0.92, 0.92, 0.90),   # yellow sticky, white notepad
               "M_Keycaps": (0.06, 0.06, 0.08), "M_KeycapsAccent": (0.10, 0.10, 0.13)}   # dark keyboard
DESK_HIDE = ["DeskLamp"]           # no lamp on the desk (reference)
# Phone in her right hand (screen-left) until the cut to line 14 (reference: she puts it away)
PHONE_TARGET = (-0.06, -0.50, 0.96)
PHONE_OFFSET = (-0.01, 0.0, 0.09)
PHONE_ROT = (-12, -7, 0)      # phone centred above her fist, hand tucked low behind it (reference)
PHONE_COLOR = (0.010, 0.010, 0.012)   # matte black
PHONE_SIZE = (0.095, 0.012, 0.190)   # cartoon scale: her head is ~0.4 m wide, so the phone matches the reference size
PHONE_GLOW = (0.72, 0.86, 1.0, 0.25)   # #DDEEFF screen glow on her chin and glasses, low power
DESK_EXTEND_LEFT = 0.25            # desk reaches further left (-X) for the monitor
DESK_RAISE = 0.10                  # taller table: desk top at her lower chest (reference)
TYPING = ((-0.06, -0.60, 0.96), (0.14, -0.58, 0.95))   # hands rest on the keyboard, not folded (reference)
PHONE_UNTIL = 14
PHONE_HIDE_SHOTS = ["claude"]        # Claude close-ups: phone away, her arm resting (reference)
MASCOT_SHOT_POS = {"claude": (0.76, -0.02)}   # close-up cheat: Claude just in front of her left shoulder
DESK_EXTEND_FRONT = 0.45           # deeper desk: room in front of Claude for the low close-up
DESK_EXTEND_RIGHT = 0.40           # room right of Claude: no desk end in his low close-up
# Head faces the camera, a touch toward screen-left (her right) like the reference; lower hz = more to screen-left
# Pose B (lines 0-13, phone up): head ~10 deg down to the phone; Pose A (14+): level, eyes slightly down to the desk
HEAD_LINE_ROT = {i: ((0.14 if i < 14 else 0.0), -0.06, (0.16 if i < 14 else 0.12)) for i in range(23)}
for i, hz in ((8, 0.05), (19, 0.12), (22, 0.12)):
    HEAD_LINE_ROT[i] = (HEAD_LINE_ROT[i][0], -0.06, hz)
PUPIL_LINE = {i: ((-0.12, -0.55) if i < 14 else (0.06, -0.04)) for i in range(23)}   # B: on the phone, A: slightly down to Claude/desk
DESK_PROPS = {
  "DeskFront": ("panel", (0.075, -0.795, 0.396, 2.35, 0.792), 0),  # closed desk front: no legs or chair under it (reference)
}
SHOT_HIDE = {"Monitor": ["maya", "maya2"], "Mug": ["claude"]}       # clean background in her close-ups (reference)
# Cameras (1080x1920, 24 fps, f/2.2). Pipeline name -> shot name:
#   Cam_Human = Cam_Maya_Phone (REF 1), Cam_Mascot = Cam_Claude (REF 2), Cam_Wide = Cam_Wide (REF 3, 5),
#   Cam_Human2 = Cam_Maya_Close (REF 4), Cam_Wide2 = Cam_End_Pullback (REF 6)
CAMS = {
  "Cam_Wide":   ((0.24, -2.15, 1.27), (0.24, 0.30, 1.02), 40, 2.2),   # medium-wide ~40mm, her centre-right, window headroom
  "Cam_Human":  ((0.42, -0.66, 1.30), (0.40, 0.30, 1.24), 31, 2.2),   # tight chest-up, face + raised phone
  "Cam_Mascot": ((0.68, -0.72, 0.96), (0.76, -0.02, 1.00), 42, 2.2),  # Claude lower-right; her shoulder/torso upper-left, face out of frame
}
EXTRA_CAMS = {                      # (loc, target, lens, fstop, focus distance)
  "Cam_Human2": ((0.39, -0.65, 1.36), (0.39, 0.30, 1.33), 36, 2.2, 0.97),   # same framing as Cam_Maya_Phone
  "Cam_Wide2":  ((0.24, -2.15, 1.27), (0.24, 0.30, 1.02), 40, 2.2, 2.38),   # end: starts on the Cam_Wide framing
}
SHOT_XFORM = {"claude": {"StickyNotes": ((0.62, -0.26), None, None)}}   # close-up: note edge in the bottom-left (reference)
CAM_PATH = {22: (36, (0.22, -2.35, 1.38), (0.22, 0.30, 1.08), 30)}   # last 36 frames: pull back to ~30mm, more desk + window
SMILE_LINES = [22]                  # "More for me." with a smile
BLINK_EVERY = 70                    # Maya blinks about every 70 frames
SQUINT_Z = 0.35                     # Claude's squint: eyes scale to 0.35 in Z
CAM_RENAME = {"Cam_Human": "Cam_Maya_Phone", "Cam_Mascot": "Cam_Claude",
              "Cam_Human2": "Cam_Maya_Close", "Cam_Wide2": "Cam_End_Pullback"}   # Cam_Wide keeps its name
