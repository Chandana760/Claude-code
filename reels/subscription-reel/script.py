"""Daily life: "Cancel before midnight" (desk set, city night). Shots follow the reference:
wide (front, monitor on the right) | claude (low close-up, her jacket soft behind) |
maya (front close-up, screen light on her face) | screen (over Claude's back: keyboard, her arm,
monitor, lamp, Navi peeking from the monitor edge) | wide2 (her + Navi floating by the monitor) |
navi (Navi close-up, her soft behind).
who (M Maya, C Claude, N Navi), text with ElevenLabs v3 tags, shot, acting, pause before (s)."""
SCRIPT = [   # the user's script (ElevenLabs v3 tags), shot for shot with the reference
  ('M', '[panicked, fast] Claude, my free trial charges me at midnight. How do I cancel?', 'wide', 'flat', 0.4),   # 0
  ('C', '[calm, flat, confident] Easy. Go to account, then subscriptions, then cancel.', 'claude', 'bounce', 0.45),   # 1
  ('M', "[shrill, panicked] There's no subscriptions tab!", 'maya', 'flat', 0.45),   # 2
  ('C', '[sheepish, lower, slow] They probably moved it. Try settings, then billing, then manage—', 'claude', 'tilt', 0.45),   # 3
  ('M', "[frantic, cutting in] It's 11:55, Claude!", 'maya', 'surprised', 0.05),   # 4 overlaps "manage—"
  ('N', '[bright, brisk] Hey, up here. Click your profile picture.', 'wide2', 'flat', 1.3),   # 5 (Navi pops up beside her first)
  ('M', '[startled, rising] Wait! Who are you?', 'maya', 'surprised', 0.35),   # 6
  ('N', '[clipped, firm] No time.', 'screen', 'flat', 0.25),   # 7
  ('N', '[brisk, clear] Open Plans and select Manage my subscription.', 'screen', 'flat', 0.2),   # 8
  ('M', '[muttering, then relieved] Okay, okay... found it.', 'maya', 'flat', 0.4),   # 9
  ('N', '[short, matter-of-fact] Now select Cancel subscription.', 'screen', 'flat', 0.3),   # 10
  ('M', '[quiet, hopeful, rising] ...Fifty percent off, though?', 'maya', 'flat', 0.12),   # 11
  ('N', "[neutral, then gentle and polite] That's an option. Would you like to reconsider?", 'screen', 'flat', 0.45),   # 12
  ('M', '[loud, desperate] One minute left. Who even are you?', 'wide2', 'flat', 0.45),   # 13
  ('N', "[warm, steady, friendly] I'm Navi. I'll guide you through every click so you don't get lost.", 'navi', 'flat', 0.4),   # 14
  ('C', '[near-whisper, deflated] ...I was close.', 'claude', 'look-away', 0.7),   # 15
]
# what ElevenLabs reads (stronger punctuation for the panic); captions keep the user's text from SCRIPT
TTS_TEXT = {
  0: "[panicked, high-pitched, breathless, talking fast] Claude! My free trial charges me at MIDNIGHT! How do I cancel?!",
  1: "[calm, flat, confident] Easy. Go to account, then subscriptions, then cancel.",
  2: "[shrill, exasperated, fast] There's NO subscriptions tab!",
  3: "[quietly, unsure, muttering] They probably moved it. [quick, matter-of-fact] Try settings... then billing... then manag—",
  4: "[frantic, shouting, cutting in] It's ELEVEN FIFTY-FIVE, Claude!",
  5: "[calling out, bright, clear] Hey. [short pause] Up here! [short pause] Click your profile picture.",
  6: "[startled, high-pitched, gasps] Wait! Who are you?!",
  7: "[clipped, firm] No time.",
  8: "[brisk, clear, quick] Open Plans and select Manage my subscription.",
  9: "[nervous, quick, high-pitched] Okay, okay... [relieved] found it!",
  10: "[short, quick, matter-of-fact] Now select Cancel subscription. [pause]",
  11: "[gasps, excited, high-pitched, quick] Fifty percent OFF, though?!",
  12: "[neutral, then gentle and polite] That's an option. Would you like to reconsider?",
  13: "[loud, desperate, panicked] ONE minute left! Who even ARE you?!",
  14: "[warm, steady, friendly] I'm Navi. I'll guide you through every click so you don't get lost. [pause]",
  15: "[deflated, sulky, mumbling] ...I was close.",
}
INSERT_SHOTS = {}   # silent cut: Navi pops up beside her before the screen shot (reference)
NAVI_IN_LEAD = 1.15
NAVI_SHOT_FLOAT = ["wide2"]
NAVI_MOVE = 13
NAVI_CAM_LINE = 14
STABILITY = {}

# ---- set: standard desk, clear city night (window bokeh), desk lamp on ----
# reference: monitor on her left (image right) turned toward her, keyboard in front, Claude front-left
# by her right hand, mug on a notepad + pen in front, orange sticky note, lamp + books by the monitor
DESK_SHIFT = (0.35, 0.0, 0.0)   # desk spans x -0.50..1.20, y -0.35..0.35: she sits at its centre
DESK_LAYOUT = {
  "Monitor":     ((1.12, 0.08), -72, 1.40),   # big, at the front-right corner turned to her (reference)
  "Keyboard":    ((0.36, -0.10), -10, None),   # under her hands: typing (reference)
  "Mug":         ((0.68, -0.22), None, None),   # in front of the keyboard on the notepad
  "Mascot_Root": ((0.20, -0.22), None, None),   # left of the keyboard by her right hand (reference)
  "DeskLamp":    ((0.74, 0.40), 105, 2.25),
}
DESK_DROP = {}
DESK_PROPS = {             # name: (kind, (x, y, z) | bokeh spec, rot_z)
  "Sticky": ("sticky", (0.86, -0.12, 0.75), 12),
  "Notepad": ("notepad", (0.68, -0.22, 0.75), -8),
  "Panel":  ("panel", (0.35, -0.32, 0.38, 1.66), 0),
  "Glass":  ("glasswall", (0, 1.35, 0, (-1.45, -0.55, 0.35, 1.25, 2.15), (2.05,), (-3.0, 3.0), (0.0, 3.6), 0.62), 0),   # black bars, navy glass
  "ArchLamp": ("archlamp", (1.18, 0.42, 0.75, 0.78, 0.14, 35), 60),   # screen-shot lamp: head over the monitor's top-left, bulb glowing
  "Bokeh":  ("bokeh", (0, 1.75, 0, 46, (-1.2, 1.8), (0.9, 2.4)), 0),
}
MONITOR_LIGHT = (30, (1.0, 0.72, 0.42), (0.42, 0.50, 1.40))    # warm-white screen light on her face (reference)
LIGHT_SET = {"Key_MayaWarm": (160, (1.05, 0.30, 1.45), (0.45, 0.58, 1.38)), "Screen_Glow": (55, None, None)}   # soft: no strong screen light on her face   # warm glow on her face from the right (reference)
LIGHT_COLORS = {"Rim_WindowPurple": (0.55, 0.65, 1.0), "Key_MayaWarm": (1.0, 0.50, 0.18)}
SKY_STOPS = [(0.40, (0.030, 0.040, 0.065)), (0.62, (0.022, 0.030, 0.052)), (0.86, (0.012, 0.016, 0.030))]
MONITOR_MODEL = "reference"
PROP_COLORS = {"M_WarmWood": (0.040, 0.024, 0.017), "M_WarmWoodDark": (0.022, 0.014, 0.010), "M_LampMetal": (0.10, 0.06, 0.04), "M_MonitorPlastic": (0.012, 0.012, 0.016), "M_Keycaps": (0.05, 0.06, 0.12), "M_KeycapsAccent": (0.08, 0.09, 0.16), "M_KeyboardBase": (0.03, 0.035, 0.06)}
DESK_HIDE = ["Plant", "Desk_Paper", "StickyNotes", "Wall", "Window_Frame", "DeskLamp", "Practical_DeskLamp"]   # the whole back is glass (reference)
SHOT_ONLY = {"ArchLamp": ["screen"]}
SHOT_HIDE = {"Mug": ["screen"], "Monitor": ["maya"]}   # clean foreground / no monitor edge in her CU (reference)   # clear foreground in the screen shot
SHOT_XFORM = {"screen": {   # screen shot looks down the desk from behind her: monitor square, keyboard pointing at it (reference)
    "Monitor": ((1.00, -0.10), -90, 1.15),
    "Keyboard": ((0.36, -0.02), 0, None),
    "Notepad": ((0.12, -0.27), 80, None),     # bottom right
    "Human_Root": ((0.45, 0.58), None, None)}}   # her hands on the keyboard, arms in from the left
NAVI_FACE_SHOT = {"screen": (-0.70, -0.14, 1.45)}     # lamp cheated in for the screen shot (reference)
EXPOSURE = -0.85
SCREEN_GLOW = 7.0
MASCOT_ROT_Z = 12
MASCOT_SHOT_ROT = {"screen": 90, "claude": 0}   # faces the monitor: watching the screen with her
HEAD_SHOT_ROT = {}
# per-line look (reference): head (nod, tilt, turn +right/to the monitor) and gaze (yaw +right, up)
_F = 0.15                      # head turn that reads as facing the camera in her CU
_SCR = (0.04, 0.0, _F + 0.05)  # face stays front, only the eyes look at the screen (reference)
HEAD_LINE_ROT = {i: (0.0, 0.0, 0.30) for i in range(16)}
HEAD_LINE_ROT.update({2: (0.0, 0.0, 0.50), 4: (0.04, 0.0, 0.30), 6: (-0.05, 0.0, 0.45), 7: (-0.05, 0.0, 0.45),
                      9: (0.04, 0.0, 0.40), 11: (0.04, 0.0, 0.40), 5: (-0.06, 0.0, 0.27), 13: (-0.06, 0.0, 0.27), 14: (-0.08, 0.0, 0.40)})
PUPIL_LINE = {2: (0.0, 0.0), 4: (0.0, 0.0), 6: (0.20, 0.10), 7: (0.20, 0.10), 9: (-0.05, -0.05), 11: (-0.05, -0.05),
              5: (0.30, 0.16), 13: (0.30, 0.16), 14: (0.15, 0.15)}
SMILE_LINES = [14]          # she smiles at Navi's intro (reference)
ARM_DROP = (-0.25, 0.10, 0.55)   # tucked against her side, out of frame
ARM_DROP_SHOTS = []  # near forearm out of frame so one arm reaches the keyboard (reference)
MASCOT_SHOT_POS = {"screen": (0.28, -0.30)}   # in front of the keyboard, back to camera (reference)   # turns to watch the monitor in the screen shot (back to camera)
RAIN = False
CITY_GLOW = 4.0
TYPING = ((-0.11, -0.62, 0.86), (0.14, -0.58, 0.85))   # hands on the keyboard, not folded (reference)
MAYA_LEGS = True          # seated legs under the desk (wide shots)
NAVI = True
NAVI_SCALE = 1.3
NAVI_RIM = True            # button-like rim round its face (reference)
NAVI_SEGMENTS = 40
NAVI_EYE_GLOW = 40.0       # eyes glow white (reference)
NAVI_EDGE_OUT = 0.10        # peeks from behind the monitor's right edge
NAVI_EDGE_DROP = 0.07
NAVI_EDGE_FRONT = 0.0   # half hidden behind the monitor edge (reference)
NAVI_SHOT_SCALE = {"screen": 0.6, "navi": 0.80, "wide2": 1.1}   # small, peeking at the monitor edge (reference)
NAVI_SPOTS = {"float": (0.86, -0.20, 1.565)}   # beside the monitor top, at her eye line (reference)
NAVI_SHOT_TGT = {"wide2": (0.44, -1.62, 1.34), "navi": (0.66, -0.65, 1.42)}
NAVI_SHOT_POS = {"navi": (0.678, -0.24, 1.446)}   # close-up: Navi in front of her, her face soft behind-left (reference)   # faces the camera when it pops up beside her
NAVI_FACE_C = (0.80, -0.55, 1.46)
NAVI_FACE_B = (0.30, -1.30, 1.30)    # floats beside her, turned to camera (reference)    # turns to camera for its intro
SCREEN_DRAW = "account"      # account-settings pages (desk_extras.draw_account)
SCREEN = [                  # (line, sec, state)
  (0, 0.0, ("account", "home", None, None, "11:52 PM")),
  (4, 0.0, ("account", "home", None, None, "11:55 PM")),
  (5, 0.3, ("account", "home", "avatar", None, "11:55 PM")),
  (8, 0.0, ("account", "menu", "plans", None, "11:56 PM")),
  (8, 1.6, ("account", "plans", "manage", None, "11:56 PM")),
  (9, 0.0, ("account", "subscription", None, None, "11:57 PM")),
  (10, 0.2, ("account", "subscription", "cancel", None, "11:58 PM")),
  (11, 0.0, ("account", "subscription", None, "offer", "11:58 PM")),
  (12, 0.3, ("account", "subscription", "keep", "offer", "11:58 PM")),
  (13, 0.0, ("account", "subscription", None, "cancelled", "11:59 PM")),
]
CAMS = {
  "Cam_Wide":   ((0.40, -1.38, 1.30), (0.66, 0.40, 1.20), 28, 2.8),   # her left of centre, monitor at the right edge
  "Cam_Human":  ((0.43, -0.62, 1.40), (0.46, 0.50, 1.29), 31, 1.8),  # head and shoulders, window bokeh behind
  "Cam_Mascot": ((0.30, -0.86, 1.00), (0.17, 0.16, 0.83), 40, 1.6),  # Claude low left, her jacket soft upper right
}
EXTRA_CAMS = {
  "Cam_Screen": ((-0.70, -0.14, 1.45), (1.00, -0.10, 1.16), 35, 2.4, 1.70),
  "Cam_Wide2":  ((0.44, -1.62, 1.34), (0.64, 0.40, 1.16), 28, 2.8, 1.75),
  "Cam_Navi":   ((0.70, -0.65, 1.43), (0.64, 0.40, 1.43), 30, 1.4, 0.41),
}
CAPTION_ENV = {"CAP_Y": "250", "CAP_SIZE": "48", "CAP_LH": "62", "CAP_W": "780", "CAP_FILL": "12,12,16,165", "CAP_R": "14"}   # reference: small bold white, dark translucent box, two lines, above her head
