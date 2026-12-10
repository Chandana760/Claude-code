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
  "Monitor":     ((-0.14, 0.08), 25, 1.0),     # screen-left, angled toward her and the camera (reference)
  "Keyboard":    ((0.40, -0.06), 0, None),      # straight in front of her
  "Mug":         ((0.16, -0.225), None, None),  # front-left, on the paper
  "StickyNotes": ((0.18, -0.215), None, None),  # paper + sticky note fully on the desk (front edge y -0.35)
  "Mascot_Root": ((0.63, -0.21), None, None),   # on the desk right of her hands, facing camera
  }
# Standard set look (purple window, lights, monitor, lamp, plant) is kept as is; only rain is added on the glass
RAIN = True
SCREEN = [(0, 0.0, "dash")]       # slate page with thick bright-blue bars and white blocks (reference)
SCREEN_GLOW = 2.5
RAIN_STRENGTH = 5.5                # brighter streaks, like the reference
MASCOT_ROT_Z = -4                  # Claude faces the camera
MASCOT_SHOT_ROT = {"claude": 2}   # in his close-up he turns to face that camera (from the front right)
DESK_HIDE = ["DeskLamp"]           # no lamp on the desk (reference)
# Phone in her right hand (screen-left) until the cut to line 14 (reference: she puts it away)
PHONE_TARGET = (-0.07, -0.55, 0.98)
PHONE_OFFSET = (0.025, 0.012, 0.07)      # her fist holds its lower-left corner, phone rising up-right (reference)
PHONE_COLOR = (0.012, 0.012, 0.016)   # black phone: reads against her lavender jacket
PHONE_SIZE = (0.078, 0.010, 0.158)
DESK_RAISE = 0.10                  # taller table: desk top at her lower chest (reference)
TYPING = ((-0.06, -0.60, 0.96), (0.14, -0.58, 0.95))   # hands rest on the keyboard, not folded (reference)
PHONE_UNTIL = 14
# Head faces the camera, a touch toward screen-left (her right) like the reference; lower hz = more to screen-left
HEAD_LINE_ROT = {i: ((0.08 if i < 14 else 0.0), -0.06, (0.08 if i < 14 else 0.12)) for i in range(23)}   # tipped down to the phone until line 14
for i, hz in ((8, 0.05), (19, 0.12), (22, 0.12)):
    HEAD_LINE_ROT[i] = (HEAD_LINE_ROT[i][0], -0.06, hz)
PUPIL_LINE = {i: (0.0, -0.25) for i in range(14)}            # eyes on the phone
DESK_PROPS = {
  "Lunch": ("lunch", (0.745, -0.17, 0.85), -8),              # her mom's lunch, end wide only
  "DeskFront": ("panel", (0.0, -0.345, 0.396, 1.70, 0.792), 0),  # closed desk front: no legs or chair under it (reference)
}
SHOT_ONLY = {"Lunch": ["wide2"]}
MASCOT_SHOT_POS = {"wide2": (0.505, -0.22)}        # end: Claude slides toward her hand to make room for the lunch
SHOT_HIDE = {"Monitor": ["maya", "maya2"]}       # clean background in her close-ups (reference)
CAMS = {                            # new angles from the reference
  "Cam_Wide":   ((0.37, -1.32, 1.20), (0.37, 0.30, 0.93), 26, 2.8),   # C: front, desk top in the lower half
  "Cam_Human":  ((0.38, -0.65, 1.32), (0.38, 0.30, 1.27), 31, 2.0),   # A: front, eye level, phone at her chest
  "Cam_Mascot": ((0.66, -1.10, 1.08), (0.63, -0.21, 0.91), 56, 1.4),  # B: low, desk level, Claude facing camera
}
EXTRA_CAMS = {                      # (loc, target, lens, fstop, focus distance)
  "Cam_Human2": ((0.39, -0.65, 1.33), (0.39, 0.30, 1.30), 36, 2.0, 0.97),   # D: tighter front close-up
  "Cam_Wide2":  ((0.37, -1.32, 1.20), (0.37, 0.30, 0.93), 26, 2.8, 1.68),   # end: pulls back
}
CAM_MOVES = [(22, "Cam_Wide2", 26, 22)]
SHOT_XFORM = {"claude": {"StickyNotes": ((0.45, -0.27), None, None)},
              "wide":  {"Monitor": ((-0.14, -0.05), 12, 0.95)},   # wides: monitor almost facing camera (reference)
              "wide2": {"Monitor": ((-0.14, -0.05), 12, 0.95)}}
