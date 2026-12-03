"""Daily life: "Cancel before midnight" (desk set, city night). Shots follow the reference:
wide (front, monitor on the right) | claude (low close-up, her jacket soft behind) |
maya (front close-up, screen light on her face) | screen (over Claude's back: keyboard, her arm,
monitor, lamp, Navi peeking from the monitor edge) | wide2 (her + Navi floating by the monitor) |
navi (Navi close-up, her soft behind).
who (M Maya, C Claude, N Navi), text with ElevenLabs v3 tags, shot, acting, pause before (s)."""
SCRIPT = [   # follows the reference reel line for line, shot for shot
  ('M', '[worried, quick] Claude! My free trial charges me at midnight. [anxious] How do I cancel?', 'wide', 'flat', 0.5),   # 0
  ('C', '[breezy, confident] Easy. Go to Account, then Subscriptions, then Cancel.', 'claude', 'bounce', 0.45),   # 1
  ('M', "[flat, frustrated] There's no Subscriptions!", 'maya', 'flat', 0.45),   # 2
  ('C', '[unbothered, quick] ...They must have moved it. Try Settings, then Billing, then Mana—', 'claude', 'tilt', 0.45),   # 3
  ('M', "[panicked, cutting in, loud] It's 11:55, Claude!", 'maya', 'surprised', 0.0),   # 4
  ('N', '[calm, friendly, clear] Hey. Up here. Click your picture.', 'screen', 'flat', 1.5),   # 5 (Navi pops up beside her first)
  ('M', '[startled] ...Who are you?', 'maya', 'surprised', 0.4),   # 6
  ('N', '[brisk, kind] No time. Payments and subscriptions.', 'screen', 'flat', 0.4),   # 7
  ('M', '[rushed, relieved] Okay, okay... found it!', 'maya', 'flat', 0.4),   # 8
  ('N', '[clear, guiding] Manage. Then Cancel.', 'screen', 'flat', 0.4),   # 9
  ('M', '[tempted, hesitant] ...Fifty percent off, though?', 'maya', 'flat', 0.5),   # 10
  ('N', '[neutral, firm] No.', 'screen', 'flat', 0.4),   # 11
  ('M', '[stressed, then curious] One minute left! [slower] Who even are you?', 'wide2', 'flat', 0.5),   # 12
  ('N', "[warm, friendly, proud] I'm Navi. I show you where to click, one step at a time.", 'navi', 'flat', 0.5),   # 13
  ('C', '[small, sulky, deadpan] ...I was close.', 'claude', 'look-away', 0.7),   # 14
]
INSERT_SHOTS = {5: ("wide2", 1.25)}   # silent cut: Navi pops up beside her before the screen shot (reference)
NAVI_IN_LEAD = 1.15
NAVI_SHOT_FLOAT = ["wide2"]
NAVI_MOVE = 12
NAVI_CAM_LINE = 13
STABILITY = {}

# ---- set: standard desk, clear city night (window bokeh), desk lamp on ----
# reference: monitor on her left (image right) turned toward her, keyboard in front, Claude front-left
# by her right hand, mug on a notepad + pen in front, orange sticky note, lamp + books by the monitor
DESK_SHIFT = (0.35, 0.0, 0.0)   # desk spans x -0.50..1.20, y -0.35..0.35: she sits at its centre
DESK_LAYOUT = {
  "Monitor":     ((1.03, -0.12), -45, 1.15),   # big, at the front-right corner turned to her (reference)
  "Keyboard":    ((0.36, -0.10), -10, None),   # under her hands: typing (reference)
  "Mug":         ((0.50, -0.27), None, None),   # in front of the keyboard on the notepad
  "Mascot_Root": ((0.13, -0.14), None, None),   # left of the keyboard by her right hand (reference)
  "DeskLamp":    ((0.74, 0.40), 105, 2.25),
}
DESK_DROP = {}
DESK_PROPS = {             # name: (kind, (x, y, z) | bokeh spec, rot_z)
  "Books":  ("books", (1.07, -0.20, 0.75), -35),
  "Sticky": ("sticky", (0.76, -0.24, 0.75), 12),
  "Notepad": ("notepad", (0.50, -0.27, 0.75), -8),
  "Panel":  ("panel", (0.35, -0.32, 0.38, 1.66), 0),
  "Glass":  ("glasswall", (0, 1.35, 0, (-1.45, -0.55, 0.35, 1.25, 2.15), (2.05,), (-3.0, 3.0), (0.0, 3.6), 0.62), 0),   # black bars, navy glass
  "ArchLamp": ("archlamp", (1.12, 0.20, 0.75, 0.74, 0.20, 50), 0),   # screen-shot lamp: head over the monitor's top-left, bulb glowing
  "Bokeh":  ("bokeh", (0, 1.75, 0, 46, (-1.2, 1.8), (0.9, 2.4)), 0),
}
MONITOR_LIGHT = (30, (1.0, 0.93, 0.85), (0.42, 0.50, 1.40))    # warm-white screen light on her face (reference)
LIGHT_SET = {"Key_MayaWarm": (45, None, None), "Screen_Glow": (12, None, None)}   # soft: no strong screen light on her face   # warm glow on her face from the right (reference)
LIGHT_COLORS = {"Rim_WindowPurple": (0.55, 0.65, 1.0)}
SKY_STOPS = [(0.40, (0.030, 0.040, 0.065)), (0.62, (0.022, 0.030, 0.052)), (0.86, (0.012, 0.016, 0.030))]
MONITOR_MODEL = "reference"
PROP_COLORS = {"M_WarmWood": (0.040, 0.024, 0.017), "M_WarmWoodDark": (0.022, 0.014, 0.010), "M_LampMetal": (0.10, 0.06, 0.04), "M_MonitorPlastic": (0.012, 0.012, 0.016), "M_Keycaps": (0.05, 0.06, 0.12), "M_KeycapsAccent": (0.08, 0.09, 0.16), "M_KeyboardBase": (0.03, 0.035, 0.06)}
DESK_HIDE = ["Plant", "Desk_Paper", "StickyNotes", "Wall", "Window_Frame", "DeskLamp", "Practical_DeskLamp"]   # the whole back is glass (reference)
SHOT_ONLY = {"ArchLamp": ["screen"]}
SHOT_HIDE = {"Mug": ["screen"], "Monitor": ["maya"]}   # clean foreground / no monitor edge in her CU (reference)   # clear foreground in the screen shot
SHOT_XFORM = {"screen": {   # screen shot looks down the desk from behind her: monitor square, keyboard pointing at it (reference)
    "Monitor": ((1.00, -0.10), -90, None),
    "Keyboard": ((0.36, -0.02), 0, None),
    "Books": ((1.00, -0.34), 10, None),       # small stack right of the monitor
    "Notepad": ((0.12, -0.27), 80, None),     # bottom right
    "Human_Root": ((0.45, 0.58), None, None)}}   # her hands on the keyboard, arms in from the left
NAVI_FACE_SHOT = {"screen": (-0.80, -0.14, 1.45)}     # lamp cheated in for the screen shot (reference)
EXPOSURE = -1.2
SCREEN_GLOW = 7.0
MASCOT_ROT_Z = 12
MASCOT_SHOT_ROT = {"screen": 90, "claude": 0}   # faces the monitor: watching the screen with her
HEAD_SHOT_ROT = {}
# per-line look (reference): head (nod, tilt, turn +right/to the monitor) and gaze (yaw +right, up)
_F = 0.15                      # head turn that reads as facing the camera in her CU
_SCR = (0.04, 0.0, _F + 0.05)  # face stays front, only the eyes look at the screen (reference)
HEAD_LINE_ROT = {i: (0.0, 0.0, 0.30) for i in range(15)}
HEAD_LINE_ROT.update({2: (0.0, 0.0, 0.50), 4: (0.04, 0.0, 0.30), 6: (-0.05, 0.0, 0.45), 8: (0.04, 0.0, 0.40),
                      10: (0.04, 0.0, 0.40), 12: (-0.08, 0.0, 0.30), 13: (-0.08, 0.0, 0.40)})
PUPIL_LINE = {2: (0.0, 0.0), 4: (0.0, 0.0), 6: (0.20, 0.10), 8: (-0.05, -0.05), 10: (-0.05, -0.05),
              12: (0.18, 0.22), 13: (0.15, 0.15)}
SMILE_LINES = [13]          # she smiles at Navi's intro (reference)
ARM_DROP = (-0.25, 0.10, 0.55)   # tucked against her side, out of frame
ARM_DROP_SHOTS = []  # near forearm out of frame so one arm reaches the keyboard (reference)
MASCOT_SHOT_POS = {"screen": (0.36, -0.27)}   # in front of the keyboard, back to camera (reference)   # turns to watch the monitor in the screen shot (back to camera)
RAIN = False
CITY_GLOW = 4.0
TYPING = ((-0.11, -0.62, 0.86), (0.14, -0.58, 0.85))   # hands on the keyboard, not folded (reference)
MAYA_LEGS = True          # seated legs under the desk (wide shots)
NAVI = True
NAVI_SCALE = 1.3
NAVI_EYE_GLOW = 40.0       # eyes glow white (reference)
NAVI_EDGE_OUT = 0.06        # peeks from behind the monitor's right edge
NAVI_EDGE_DROP = 0.07
NAVI_EDGE_FRONT = -0.02   # half hidden behind the monitor edge (reference)
NAVI_SHOT_SCALE = {"screen": 0.6}   # small, peeking at the monitor edge (reference)
NAVI_SPOTS = {"float": (0.76, -0.06, 1.42)}
NAVI_FACE_C = (0.80, -0.55, 1.46)
NAVI_FACE_B = (0.30, -1.30, 1.30)    # floats beside her, turned to camera (reference)    # turns to camera for its intro
SCREEN_DRAW = "account"      # account-settings pages (desk_extras.draw_account)
SCREEN = [                  # (line, sec, state)
  (0, 0.0, ("account", "home", None, None, "11:52 PM")),
  (4, 0.0, ("account", "home", None, None, "11:55 PM")),
  (5, 0.3, ("account", "home", "avatar", None, "11:55 PM")),
  (7, 0.3, ("account", "menu", "plans", None, "11:56 PM")),
  (8, 0.0, ("account", "subscription", None, None, "11:57 PM")),
  (9, 0.2, ("account", "subscription", "cancel", None, "11:58 PM")),
  (10, 0.0, ("account", "subscription", None, "offer", "11:58 PM")),
  (11, 0.0, ("account", "subscription", None, "cancelled", "11:59 PM")),
]
CAMS = {
  "Cam_Wide":   ((-0.05, -1.85, 1.45), (0.62, 0.30, 0.98), 40, 2.8),   # her left of centre, monitor at the right edge
  "Cam_Human":  ((0.43, -0.62, 1.38), (0.45, 0.50, 1.27), 30, 1.8),  # head and shoulders, window bokeh behind
  "Cam_Mascot": ((0.15, -0.80, 0.82), (0.18, 0.26, 1.04), 34, 1.6),  # Claude low left, her jacket soft upper right
}
EXTRA_CAMS = {
  "Cam_Screen": ((-0.80, -0.14, 1.45), (1.00, -0.12, 1.12), 38, 2.4, 1.85),
  "Cam_Wide2":  ((-0.04, -1.80, 1.45), (0.62, 0.30, 1.00), 40, 2.8, 2.05),
  "Cam_Navi":   ((0.70, -0.55, 1.44), (0.73, 0.55, 1.33), 28, 2.8, 0.50),
}
