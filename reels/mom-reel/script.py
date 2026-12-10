"""Daily life: "My mom asked" (desk set, rainy night). Shots follow the reference:
maya  (A: front close-up, phone in her hand, rain window behind)
claude (B: low desk-level close-up, Claude faces camera, her shoulder soft behind)
wide  (C: front, monitor left, mug + paper front-left, Claude right of her hands)
maya2 (D: tighter front close-up, phone put away)
wide2 (end: wide that slowly pulls back, lunch on the desk)
who, text with ElevenLabs v3 tags, shot, acting, pause before (s)."""
SCRIPT = [
  ('M', "[amused, matter-of-fact, quiet] Claude, my mom actually thinks you're a person.", 'maya', 'flat', 0.3),   # 0
  ('C', '[pause, curious, careful] What did you say?', 'claude', 'tilt', 0.35),   # 1
  ('M', '[flat, casual] That I work with Claude all night.', 'maya', 'flat', 0.35),   # 2
  ('C', '[thoughtful, dry] Well, that does sound like a person.', 'claude', 'look-away', 0.35),   # 3
  ('M', "[deadpan, reading] She asked if you've eaten.", 'maya', 'flat', 0.4),   # 4
  ('C', "[simple, honest] I haven't.", 'claude', 'bounce', 0.3),   # 5
  ('M', '[deadpan, reading] She asked what your parents do for a living.', 'maya', 'flat', 0.4),   # 6
  ('C', "[hesitant, slow] That's a little complicated.", 'claude', 'squint', 0.35),   # 7
  ('M', "[flat, a little amused] She also asked if you're single.", 'wide', 'flat', 0.45),   # 8
  ('C', '[matter-of-fact, careful] Technically, there are millions of me.', 'claude', 'tilt', 0.4),   # 9
  ('M', "[quick, flat] I'm not telling her that.", 'maya', 'flat', 0.35),   # 10
  ('C', "[calm, gentle] Tell her I'm an AI.", 'claude', 'bounce', 0.35),   # 11
  ('M', '[flat] I told her. [softer, quoting her mom] She said, "Still, is he nice to you?"', 'maya', 'flat', 0.4),   # 12
  ('C', '[pause, unsure, quiet] Am I?', 'claude', 'look-away', 0.5),   # 13
  ('M', '[dry, teasing] You agree with me about forty times a day.', 'maya2', 'flat', 0.45),   # 14
  ('C', "[careful, honest] That's not quite the same.", 'claude', 'squint', 0.35),   # 15
  ('M', '[softer, conceding] No, you did remind me to get some sleep.', 'maya2', 'flat', 0.4),   # 16
  ('C', '[curious, hopeful] Did you?', 'claude', 'tilt', 0.3),   # 17
  ('M', '[flat, deadpan] No.', 'maya2', 'flat', 0.45),   # 18
  ('C', '[gentle, firm] Tell her I said to get some sleep.', 'wide', 'bounce', 0.4),   # 19
  ('M', "[warm, casual] She's sending you lunch tomorrow.", 'maya2', 'flat', 0.45),   # 20
  ('C', "[simple, gentle] I don't eat.", 'claude', 'look-away', 0.3),   # 21
  ('M', '[pleased, little smile] More for me.', 'wide2', 'flat', 0.4),   # 22
]
CAPTIONS = {}
STABILITY = {}

DESK_LAYOUT = {
  "Monitor":     ((-0.45, 0.05), 20, 1.0),      # big monitor at left, nearly facing camera; dark window gap before her shoulder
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
PHONE_TARGET = (0.06, -0.55, 0.98)
PHONE_OFFSET = (0.0, -0.02, 0.105)      # phone centred above her fist, hand tucked low behind it (reference)
PHONE_COLOR = (0.010, 0.010, 0.012)   # matte black
PHONE_SIZE = (0.095, 0.012, 0.190)   # cartoon scale: her head is ~0.4 m wide, so the phone matches the reference size
PHONE_GLOW = (0.72, 0.86, 1.0, 0.25)   # #DDEEFF screen glow on her chin and glasses, low power
DESK_EXTEND_LEFT = 0.25            # desk reaches further left (-X) for the monitor
DESK_RAISE = 0.10                  # taller table: desk top at her lower chest (reference)
TYPING = ((-0.06, -0.60, 0.96), (0.14, -0.58, 0.95))   # hands rest on the keyboard, not folded (reference)
PHONE_UNTIL = 14
PHONE_HIDE_SHOTS = ["claude"]        # Claude close-ups: phone away, her arm resting (reference)
MASCOT_SHOT_POS = {"claude": (0.68, -0.22)}   # close-up cheat: Claude a little right, clear of her face
# Head faces the camera, a touch toward screen-left (her right) like the reference; lower hz = more to screen-left
# Pose B (lines 0-13, phone up): head ~10 deg down to the phone; Pose A (14+): level, eyes slightly down to the desk
HEAD_LINE_ROT = {i: ((0.15 if i < 14 else 0.0), -0.06, (0.08 if i < 14 else 0.12)) for i in range(23)}
for i, hz in ((8, 0.05), (19, 0.12), (22, 0.12)):
    HEAD_LINE_ROT[i] = (HEAD_LINE_ROT[i][0], -0.06, hz)
PUPIL_LINE = {i: ((0.0, -0.35) if i < 14 else (0.05, -0.12)) for i in range(23)}   # B: on the phone, A: slightly down to Claude/desk
DESK_PROPS = {
  "DeskFront": ("panel", (-0.125, -0.345, 0.396, 1.95, 0.792), 0),  # closed desk front: no legs or chair under it (reference)
}
SHOT_HIDE = {"Monitor": ["maya", "maya2"]}       # clean background in her close-ups (reference)
# Cameras (1080x1920, 24 fps, f/2.2). Pipeline name -> shot name:
#   Cam_Human = Cam_Maya_Phone (REF 1), Cam_Mascot = Cam_Claude (REF 2), Cam_Wide = Cam_Wide (REF 3, 5),
#   Cam_Human2 = Cam_Maya_Close (REF 4), Cam_Wide2 = Cam_End_Pullback (REF 6)
CAMS = {
  "Cam_Wide":   ((0.24, -2.15, 1.27), (0.24, 0.30, 1.02), 40, 2.2),   # medium-wide ~40mm, her centre-right, window headroom
  "Cam_Human":  ((0.37, -0.66, 1.30), (0.37, 0.30, 1.24), 31, 2.2),   # tight chest-up, face + raised phone
  "Cam_Mascot": ((1.00, -1.30, 1.75), (0.62, -0.22, 0.95), 60, 2.2),  # Claude lower-right; her shoulder/torso upper-left, face out of frame
}
EXTRA_CAMS = {                      # (loc, target, lens, fstop, focus distance)
  "Cam_Human2": ((0.39, -0.65, 1.36), (0.39, 0.30, 1.33), 36, 2.2, 0.97),   # same framing as Cam_Maya_Phone
  "Cam_Wide2":  ((0.25, -2.05, 1.33), (0.25, 0.30, 1.05), 33, 2.2, 2.38),   # end pull-back to ~30mm
}
CAM_MOVES = [(22, "Cam_Wide2", 33, 30)]
SHOT_XFORM = {"claude": {"StickyNotes": ((0.31, -0.27), None, None)}}   # close-up: note edge in the bottom-left (reference)
