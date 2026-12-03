"""Daily life: "Cancel before midnight" (desk set, city night). Shots follow the reference:
wide (front, monitor on the right) | claude (low close-up, her jacket soft behind) |
maya (front close-up, screen light on her face) | screen (over Claude's back: keyboard, her arm,
monitor, lamp, Navi peeking from the monitor edge) | wide2 (her + Navi floating by the monitor) |
navi (Navi close-up, her soft behind).
who (M Maya, C Claude, N Navi), text with ElevenLabs v3 tags, shot, acting, pause before (s)."""
SCRIPT = [
  ('M', '[worried, quick] Claude, my free trial charges me at midnight. [anxious] How do I cancel?', 'wide', 'flat', 0.15),   # 0
  ('C', '[breezy, confident] Easy. Go to account, then subscriptions, then cancel.', 'claude', 'bounce', 0.35),   # 1
  ('M', "[flat, frustrated] There's no subscriptions tab.", 'maya', 'flat', 0.35),   # 2
  ('C', '[unbothered, quick] They probably moved it. Try settings, then billing, then manage—', 'claude', 'tilt', 0.35),   # 3
  ('M', "[panicked, cutting in, loud] It's 11:55, Claude!", 'maya', 'surprised', 0.0),   # 4
  ('N', '[calm, friendly, clear] Hey, up here. Click your profile picture.', 'screen', 'flat', 0.5),   # 5
  ('M', '[startled, high] Wait! Who are you?', 'maya', 'surprised', 0.3),   # 6
  ('N', '[brisk, kind] No time.', 'screen', 'flat', 0.3),   # 7
  ('N', '[clear, guiding] Open Plans and select Manage my subscription.', 'screen', 'flat', 0.25),   # 8
  ('M', '[rushed, relieved] Okay, okay, found it.', 'maya', 'flat', 0.35),   # 9
  ('N', '[clear, guiding] Now select Cancel subscription.', 'screen', 'flat', 0.3),   # 10
  ('M', '[tempted, hesitant] Fifty percent off, though?', 'maya', 'flat', 0.5),   # 11
  ('N', '[neutral, patient] That\'s an option. [gently teasing] Would you like to reconsider?', 'screen', 'flat', 0.35),   # 12
  ('M', '[stressed, then curious] One minute left. [slower] Who even are you?', 'wide2', 'flat', 0.4),   # 13
  ('N', "[warm, friendly, proud] I'm Navi. I'll guide you through every click so you don't get lost.", 'navi', 'flat', 0.4),   # 14
  ('C', '[small, sulky, deadpan] I was close.', 'claude', 'look-away', 0.7),   # 15
]
CAPTIONS = {12: "That's an option. Would you like to reconsider??"}
STABILITY = {}

# ---- set: standard desk, clear city night (window bokeh), desk lamp on ----
# reference: monitor on her left (image right) turned toward her, keyboard in front, Claude front-left
# by her right hand, mug on a notepad + pen in front, orange sticky note, lamp + books by the monitor
DESK_SHIFT = (0.35, 0.0, 0.0)   # desk spans x -0.50..1.20, y -0.35..0.35: she sits at its centre
DESK_LAYOUT = {
  "Monitor":     ((0.93, 0.14), -33, 1.08),
  "Keyboard":    ((0.36, -0.10), -10, None),   # under her hands: typing (reference)
  "Mug":         ((0.50, -0.27), None, None),   # in front of the keyboard on the notepad
  "Mascot_Root": ((0.07, -0.10), None, None),   # left of the keyboard by her right hand (reference)
  "DeskLamp":    ((0.74, 0.40), 105, 2.25),
}
DESK_DROP = {}
DESK_PROPS = {             # name: (kind, (x, y, z) | bokeh spec, rot_z)
  "Books":  ("books", (1.07, -0.20, 0.75), -35),
  "Sticky": ("sticky", (0.76, -0.24, 0.75), 12),
  "Notepad": ("notepad", (0.50, -0.27, 0.75), -8),
  "Panel":  ("panel", (0.35, -0.32, 0.38, 1.66), 0),
  "Bokeh":  ("bokeh", (0, 1.75, 0, 46, (-1.2, 1.8), (0.9, 2.4)), 0),
}
MONITOR_LIGHT = (30, (1.0, 0.93, 0.85), (0.42, 0.50, 1.40))    # warm-white screen light on her face (reference)
LIGHT_COLORS = {"Rim_WindowPurple": (0.55, 0.65, 1.0)}
SKY_STOPS = [(0.40, (0.030, 0.040, 0.065)), (0.62, (0.022, 0.030, 0.052)), (0.86, (0.012, 0.016, 0.030))]
MONITOR_MODEL = "reference"
PROP_COLORS = {"M_LampMetal": (0.10, 0.06, 0.04), "M_MonitorPlastic": (0.012, 0.012, 0.016), "M_Keycaps": (0.05, 0.06, 0.12), "M_KeycapsAccent": (0.08, 0.09, 0.16), "M_KeyboardBase": (0.03, 0.035, 0.06)}
DESK_HIDE = ["Plant", "Desk_Paper", "StickyNotes"]
SHOT_ONLY = {"DeskLamp": ["screen"]}
SHOT_HIDE = {"Mug": ["screen"], "Notepad": ["screen"], "Monitor": ["maya"]}   # clean foreground / no monitor edge in her CU (reference)   # clear foreground in the screen shot
SHOT_XFORM = {"screen": {   # screen shot over her right shoulder, monitor square to camera (reference cheat)
    "Monitor": ((0.36, -0.27), -139, None),
    "DeskLamp": ((0.72, -0.28), 300, 2.0),     # shade over the monitor's top-left
    "Books": ((0.14, -0.29), -30, None)}}   # lamp left of the monitor, shade visible (reference)
NAVI_FACE_SHOT = {"screen": (-0.43, 0.63, 1.25)}     # lamp cheated in for the screen shot (reference)
EXPOSURE = -1.2
SCREEN_GLOW = 7.0
MASCOT_ROT_Z = 12
MASCOT_SHOT_ROT = {"screen": 15}   # faces the monitor: watching the screen with her
HEAD_SHOT_ROT = {}
# per-line look (reference): head (nod, tilt, turn +right/to the monitor) and gaze (yaw +right, up)
_F = 0.15                      # head turn that reads as facing the camera in her CU
_SCR = (0.04, 0.0, _F + 0.05)  # face stays front, only the eyes look at the screen (reference)
HEAD_LINE_ROT = {i: (0.0, 0.0, _F) for i in range(16)}
HEAD_LINE_ROT.update({2: _SCR, 4: (0.06, 0.0, _F - 0.06), 5: _SCR, 6: (-0.06, 0.0, _F + 0.05), 7: _SCR, 8: _SCR,
                      9: _SCR, 10: _SCR, 11: _SCR, 12: _SCR, 13: (-0.08, 0.0, _F), 14: (-0.08, 0.0, _F + 0.10)})
PUPIL_LINE = {2: (0.22, 0.0), 4: (-0.15, -0.10), 5: (0.20, 0.05), 6: (0.15, 0.22), 7: (0.22, 0.0), 8: (0.22, 0.0),
              9: (0.22, 0.0), 10: (0.22, 0.0), 11: (0.22, 0.0), 12: (0.22, 0.0), 13: (0.18, 0.22), 14: (0.15, 0.15)}
SMILE_LINES = [14]          # she smiles at Navi's intro (reference)
ARM_DROP = (-0.25, 0.10, 0.55)   # tucked against her side, out of frame
ARM_DROP_SHOTS = ["screen"]  # near forearm out of frame so one arm reaches the keyboard (reference)
MASCOT_SHOT_POS = {"screen": (0.12, -0.20)}   # in front of the keyboard, back to camera (reference)   # turns to watch the monitor in the screen shot (back to camera)
RAIN = False
CITY_GLOW = 4.0
TYPING = ((-0.11, -0.62, 0.86), (0.14, -0.58, 0.85))   # hands on the keyboard, not folded (reference)
MAYA_LEGS = True          # seated legs under the desk (wide shots)
NAVI = True
NAVI_SCALE = 1.3
NAVI_EYE_GLOW = 40.0       # eyes glow white (reference)
NAVI_EDGE_OUT = 0.0        # peeks from behind the monitor's right edge
NAVI_EDGE_DROP = 0.09
NAVI_SPOTS = {"float": (0.80, -0.04, 1.50)}
NAVI_FACE_C = (0.80, -0.55, 1.46)
NAVI_FACE_B = (0.30, -1.30, 1.30)    # floats beside her, turned to camera (reference)    # turns to camera for its intro
SCREEN_DRAW = "account"      # account-settings pages (desk_extras.draw_account)
SCREEN = [                  # (line, sec, state)
  (0, 0.0, ("account", "home", None, None, "11:52 PM")),
  (4, 0.0, ("account", "home", None, None, "11:55 PM")),
  (5, 0.9, ("account", "home", "avatar", None, "11:55 PM")),
  (8, 0.2, ("account", "menu", "plans", None, "11:56 PM")),
  (8, 1.6, ("account", "plans", "manage", None, "11:57 PM")),
  (9, 0.0, ("account", "subscription", None, None, "11:57 PM")),
  (10, 0.6, ("account", "subscription", "cancel", None, "11:58 PM")),
  (11, 0.0, ("account", "subscription", None, "offer", "11:58 PM")),
  (12, 0.4, ("account", "subscription", "cancel_anyway", "offer", "11:59 PM")),
  (14, 0.0, ("account", "subscription", None, "cancelled", "11:59 PM")),
]
CAMS = {
  "Cam_Wide":   ((0.22, -1.30, 1.10), (0.40, 0.30, 1.04), 32, 2.8),
  "Cam_Human":  ((0.43, -0.58, 1.40), (0.45, 0.50, 1.36), 36, 1.8),
  "Cam_Mascot": ((0.24, -1.00, 0.81), (0.09, -0.10, 0.87), 55, 1.6),
}
EXTRA_CAMS = {
  "Cam_Screen": ((-0.43, 0.63, 1.25), (0.375, -0.26, 1.00), 28, 2.4, 1.20),
  "Cam_Wide2":  ((0.26, -1.10, 1.22), (0.44, 0.30, 1.12), 24, 2.4, 1.50),
  "Cam_Navi":   ((0.80, -0.55, 1.46), (0.66, 0.55, 1.42), 28, 2.8, 0.52),
}
