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
  "Monitor":     ((-0.24, 0.12), 14, 1.12),     # screen-left, angled toward her and the camera (reference)
  "Keyboard":    ((0.40, -0.06), 0, None),      # straight in front of her
  "Mug":         ((0.15, -0.24), None, None),   # front-left, on the paper
  "StickyNotes": ((0.22, -0.29), None, None),
  "Mascot_Root": ((0.64, -0.20), None, None),   # on the desk right of her hands, facing camera
  "DeskLamp":    ((1.10, 0.32), None, None),    # back right corner, clear of her and Claude
}
# Standard set look (purple window, lights, monitor, lamp, plant) is kept as is; only rain is added on the glass
RAIN = True
RAIN_STRENGTH = 5.5                # brighter streaks, like the reference
MASCOT_ROT_Z = -4                  # Claude faces the camera
# Phone in her right hand (screen-left) until the cut to line 14 (reference: she puts it away)
PHONE_TARGET = (0.0, -0.55, 1.07)
PHONE_OFFSET = (0.0, 0.0, 0.035)
PHONE_UNTIL = 14
HEAD_LINE_ROT = {i: (0.10, 0.0, 0.0) for i in range(14)}     # head tipped down toward the phone
PUPIL_LINE = {i: (0.0, -0.25) for i in range(14)}            # eyes on the phone
DESK_PROPS = {
  "Lunch": ("lunch", (0.86, -0.16, 0.75), -12),              # her mom's lunch, end wide only
}
SHOT_ONLY = {"Lunch": ["wide2"]}
SHOT_HIDE = {"Monitor": ["maya", "maya2"]}       # clean background in her close-ups (reference)
CAMS = {                            # new angles from the reference
  "Cam_Wide":   ((0.38, -1.55, 1.34), (0.40, 0.30, 1.04), 32, 2.8),   # C: front, desk top in the lower half
  "Cam_Human":  ((0.40, -0.62, 1.28), (0.39, 0.30, 1.22), 34, 2.0),   # A: front, eye level, phone at her chest
  "Cam_Mascot": ((0.61, -0.80, 0.87), (0.64, -0.10, 0.86), 43, 1.4),  # B: low, desk level, Claude facing camera
}
EXTRA_CAMS = {                      # (loc, target, lens, fstop, focus distance)
  "Cam_Human2": ((0.40, -0.60, 1.36), (0.39, 0.30, 1.29), 40, 2.0, 0.95),   # D: tighter front close-up
  "Cam_Wide2":  ((0.38, -1.55, 1.34), (0.40, 0.30, 1.04), 32, 2.8, 1.90),   # end: pulls back
}
CAM_MOVES = [(22, "Cam_Wide2", 32, 26)]   # ending: slow pull back (reference)
