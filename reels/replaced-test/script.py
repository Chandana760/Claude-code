"""Test shots: "Am I going to be replaced?" (standard desk set, dusk). Four shots only, built to
match the user's reference stills: Maya CU (face front, eye level), Claude CU (low, centred,
her body soft upper right with the keyboard behind him), Maya CU, Claude CU."""
SCRIPT = [
  ('M', "[quietly] Claude. Am I going to be replaced?", 'maya', 'worried', 0.3),
  ('C', "[curious] By who?", 'claude', 'tilt', 0.4),
  ('M', "[flat] By you.", 'maya2', 'flat', 0.4),
  ('C', "[gently] Do you want the real answer?", 'claude', 'bounce', 0.5),
  ('M', "[quietly] Always.", 'maya2', 'flat', 0.5),
]
# dusk window: warm peach-pink low, dusty lavender above (reference)
SKY_STOPS = [(0.50, (0.80, 0.30, 0.16)), (0.60, (0.55, 0.22, 0.30)), (0.70, (0.22, 0.24, 0.42)), (0.78, (0.18, 0.20, 0.36))]   # sunset: peach-pink low -> lavender-blue high (reference)
EXPOSURE = -1.0
CAMS = {"Cam_Human":  ((0.44, -0.72, 1.38), (0.41, 0.50, 1.33), 40, 1.8),   # eye level, head fills the width, shoulders at the bottom (reference)
        "Cam_Mascot": ((0.16, -1.25, 0.80), (0.14, -0.20, 0.98), 60, 1.8),  # desk level, Claude low, her body soft upper right
        "Cam_Wide":   ((0.20, -1.45, 1.08), (0.15, 0.30, 1.13), 30, 2.8)}
SHOT_HIDE = {"Monitor": ["claude"], "DeskLamp": ["maya", "maya2"]}   # clean backgrounds like the reference
HEAD_LINE_ROT = {0: (0.0, 0.0, 0.45), 1: (0.0, 0.0, 0.25), 2: (0.0, 0.0, 0.25), 3: (0.0, 0.0, 0.25), 4: (0.0, 0.0, 0.25)}   # her close-ups: face turned a little to frame-right, hair fuller on the left (reference)
PUPIL_LINE = {0: (-0.03, 0.0), 1: (-0.15, -0.05), 2: (0.0, 0.0), 3: (-0.15, -0.05), 4: (0.0, 0.0)}   # eyes toward Claude
DESK_PROPS = {"Bokeh": ("bokeh", (0, 1.75, 0, 7, (-0.7, 0.0), (1.00, 1.35)), 0)}   # warm city lights behind (Claude CU)
CITY_GLOW = 3.0
DESK_HIDE = ["City_Far_Buildings", "City_Far_LightsBlue", "City_Far_LightsYellow", "City_Near_Buildings", "City_Near_LightsBlue", "City_Near_LightsYellow"]   # open pastel sky, only the dark near block (reference)
# captions (reference): grey pill at the top, two short lines, larger type
CAPTION_ENV = {"CAP_Y": "150", "CAP_SIZE": "54", "CAP_LH": "66", "CAP_W": "560", "CAP_FILL": "62,64,72,225", "CAP_R": "28"}
# "By you." / "Always.": straight-on, head centred and a little lower in frame (reference)
EXTRA_CAMS = {"Cam_Human2": ((0.43, -0.72, 1.40), (0.43, 0.50, 1.43), 40, 1.8, 1.10)}
