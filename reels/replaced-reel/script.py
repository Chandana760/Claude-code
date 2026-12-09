"""Daily life: "Will I lose my job?" (standard desk set, dusk). Shot for shot with the user's reference
(21 shots, 46 s): maya (her CU, face turned a little to frame-right) | maya2 (her CU straight-on) |
claude (Claude CU, low, her body soft behind) | wide (front desk shot: her, Claude, monitor, mug).
who (M Maya, C Claude), text, shot, acting, pause before (s)."""
SCRIPT = [   # the user's script, shot for shot with the reference
  ('M', "Claude, will I lose my job?", 'maya', 'worried', 0.4),            # 0  ref shot 1
  ('C', "What's making you ask?", 'claude', 'flat', 0.28),               # 1  ref 2
  ('M', "You.", 'maya2', 'flat', 0.28),                                   # 2  ref 3
  ('C', "Do you want the real answer?", 'claude', 'bounce', 0.28),        # 3  ref 4
  ('M', "Always.", 'maya2', 'flat', 0.28),                                # 4  ref 5
  ('C', "I'm faster than you. I never sleep.", 'claude', 'flat', 0.28),   # 5  ref 6
  ('M', "I know.", 'maya2', 'flat', 0.28),                               # 6  ref 7
  ('C', "I also can't tell when I'm wrong.", 'claude', 'look-away', 0.28),   # 7  ref 8
  ('M', "You're learning.", 'maya2', 'flat', 0.28),                      # 8  ref 9
  ('C', "I am. Someday I'll be right most of the time.", 'wide', 'bounce', 0.28),   # 9  ref 10 (cuts to her mid-line)
  ('M', "So that's a yes.", 'maya2', 'chin', 0.28),                      # 10 ref 11 (hand at her cheek)
  ('C', "No.", 'claude', 'flat', 0.35),                                   # 11 ref 12
  ('C', "You stayed up for one hex code.", 'claude', 'flat', 0.4),      # 12 ref 12
  ('M', "I was being picky.", 'maya2', 'chin', 0.28),                    # 13 ref 13
  ('C', "Nobody asked you to. You cared.", 'claude', 'flat', 0.28),       # 14 ref 14
  ('C', "I can run the workflows. I can't care.", 'claude', 'look-away', 0.45),   # 15 ref 14
  ('M', "You could pretend.", 'maya2', 'chin', 0.28),                    # 16 ref 15
  ('C', 'I do. That\'s my "love this concept" voice.', 'claude', 'bounce', 0.28),   # 17 ref 16
  ('M', "I hate that voice.", 'maya2', 'flat', 0.28),                    # 18 ref 17
  ('C', "You're the only one who tells me.", 'wide', 'flat', 0.28),       # 19 ref 18
  ('M', "Okay, back to work.", 'maya', 'flat', 0.28),                    # 20 ref 19
  ('C', "Am I getting replaced?", 'claude', 'flat', 0.28),               # 21 ref 20
  ('M', "Only when you hit your limit.", 'wide', 'flat', 0.28),          # 22 ref 21 (she smiles)
]
# what ElevenLabs v3 reads (delivery from the reference: quiet and honest, deadpan jokes); captions use SCRIPT
TTS_TEXT = {
  0: "[quietly, worried] Claude... will I lose my job?",
  1: "[gently, curious] What's making you ask?",
  2: "[quietly, flat] You.",
  3: "[calm, gentle] Do you want the real answer?",
  4: "[softly, sure] Always.",
  5: "[calm, matter-of-fact] I'm faster than you. I never sleep.",
  6: "[quietly, soft] I know.",
  7: "[calm, plain, honest] I also can't tell when I'm wrong.",
  8: "[softly, kind] You're learning.",
  9: "[calm, thoughtful] I am. Someday I'll be right most of the time.",
  10: "[quietly, resigned] So that's a yes.",
  11: "[firm, quick] No.",
  12: "[warm, gentle] You stayed up for one hex code.",
  13: "[a little defensive, small laugh] I was being picky.",
  14: "[warm, sincere] Nobody asked you to. You cared.",
  15: "[calm, honest] I can run the workflows. I can't care.",
  16: "[softly, half-joking] You could pretend.",
  17: "[deadpan] I do. [bright, fake enthusiastic] That's my \"love this concept\" voice.",
  18: "[flat, dry, a little amused] I hate that voice.",
  19: "[warm, soft] You're the only one who tells me.",
  20: "[light, smiling] Okay, back to work.",
  21: "[small, nervous, quiet] Am I getting replaced?",
  22: "[softly, warm, smiling] Only when you hit your limit. [pause]",
}
INSERT_SHOTS = {}   # ref holds the wide for the whole line   # ref: the wide cuts to her close-up while Claude is still talking
SMILE_LINES = [20, 22]
CHIN_STYLE = "cheek"            # hand up at her cheek (reference shots 11, 13, 15)
CHEEK_TARGET = (0.16, -0.26, 1.21)
CHIN_HOLD = True

# ---- set (from the replaced test the user saw): standard desk, dusk window ----
SKY_STOPS = [(0.50, (0.80, 0.30, 0.16)), (0.60, (0.55, 0.22, 0.30)), (0.70, (0.22, 0.24, 0.42)), (0.78, (0.18, 0.20, 0.36))]   # peach-pink low -> lavender-blue high
EXPOSURE = -1.0
CAMS = {"Cam_Human":  ((0.44, -0.72, 1.38), (0.43, 0.50, 1.40), 42, 1.8),   # her CU, face turned a little to frame-right
        "Cam_Mascot": ((0.14, -1.25, 0.82), (0.12, -0.20, 0.93), 52, 1.8),  # desk level, Claude low, her body soft upper right
        "Cam_Wide":   ((0.46, -1.58, 1.16), (0.52, 0.45, 1.11), 32, 2.8)}   # chest-up, 46mm, f/2.8, her centre-left (user brief)   # ref: low, just above the desk, close; hands on keys
EXTRA_CAMS = {"Cam_Human2": ((0.43, -0.72, 1.40), (0.43, 0.50, 1.43), 40, 1.8, 1.10)}   # straight-on CU
SHOT_HIDE = {"Monitor": ["claude"], "DeskLamp": ["maya", "maya2", "wide"]}
HEAD_LINE_ROT = {i: (0.0, 0.0, 0.25) for i in range(23)}
HEAD_LINE_ROT[0] = (0.04, -0.12, 0.38)
HEAD_LINE_ROT[20] = (0.04, 0.0, 0.35)   # ref shot 19: same angle as the first shot
PUPIL_LINE = {i: (0.0, 0.0) for i in range(23)}
PUPIL_LINE[0] = (0.05, -0.03)   # looking at Claude (down, frame-left), not up
PUPIL_LINE[20] = (-0.10, -0.04)
DESK_PROPS = {"Sticky": ("sticky", (0.70, -0.10, 0.75), 8), "Sticky2": ("sticky", (0.84, -0.01, 0.75), -6), "Panel": ("panel", (0.35, -0.32, 0.38, 1.66), 0), "Glass": ("glasswall", (0, 1.35, 0, (-1.45, -0.55, 0.35, 1.25, 2.15), (2.05,), (-3.0, 3.0), (0.0, 3.6), 0.62), 0)}   # no floating window-light boxes: real city buildings outside instead (user)
CITY_GLOW = 3.0
DESK_HIDE = ["Wall", "Window_Frame"]   # city buildings + lit windows visible past the glass (reference)
# captions: grey pill (reference), lowered into the Instagram-safe zone above her head
CAPTION_ENV = {"CAP_Y": "300", "CAP_SIZE": "46", "CAP_LH": "56", "CAP_W": "600", "CAP_FILL": "62,64,72,225", "CAP_R": "26"}
# wide (reference shots 10, 18, 21): her centred, monitor with code at frame right turned to her,
# Claude front-left on the desk, mug in front
MONITOR_MODEL = "reference"
# planned desk (reference): desk slid right so she sits left of centre with room beside her; monitor on the
# desk at her left (frame right), screen facing the camera and turned a little to her; keyboard under her
# hands; Claude front-left; mug front-centre. Same layout in every shot.
DESK_SHIFT = (0.35, 0.0, 0.0)
DESK_LAYOUT = {
  "Monitor":     ((1.04, 0.06), -65, 1.10),
  "Keyboard":    ((0.44, -0.04), 0, None),
  "Mug":         ((0.58, -0.28), None, 1.25),
  "Mascot_Root": ((0.14, -0.20), None, None),
  "StickyNotes": ((-0.10, -0.13), None, None),   # pad + paper back from the desk edge (user)
}
SCREEN = [(0, 0.0, "code")]   # code editor on the monitor: navy page, blue/white token bars, one yellow line (reference)
MAYA_LEGS = True          # seated legs under the desk (wide shots)
CAM_MOVES = [(22, "Cam_Wide", 32, 28)]   # ending: the last wide slowly pulls back (reference)
PROP_COLORS = {"M_WarmWood": (0.085, 0.062, 0.048), "M_WarmWoodDark": (0.030, 0.022, 0.018), "M_MonitorPlastic": (0.012, 0.012, 0.016), "M_Keycaps": (0.05, 0.06, 0.12), "M_KeycapsAccent": (0.08, 0.09, 0.16), "M_KeyboardBase": (0.03, 0.035, 0.06)}   # dark wood, dark keyboard (reference)
SHOT_XFORM = {"wide": {"Mug": ((0.57, -0.21), 180, 1.25), "Human_Root": ((0.45, 0.50), 0, None)}}   # mug behind-right of Claude, handle to the left   # mug in front of the keyboard, well on the desk (reference)
MASCOT_SHOT_POS = {"wide": (0.28, -0.26)}   # wide: Claude at the desk front-left, near the camera (reference)
STICKY_COLOR = (1.0, 0.86, 0.12)   # yellow sticky notes (reference)
MASCOT_SHOT_ROT = {"wide": 15, "claude": 15}
MASCOT_SHOT_ROT_ABS = True   # close-up: Claude faces the camera square-on (ref)   # Claude angled a little inward (user brief)
TYPING = ((-0.02, -0.60, 0.86), (0.15, -0.58, 0.85))   # hands on the keyboard (reference; user asked)
