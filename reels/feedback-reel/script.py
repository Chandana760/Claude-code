"""Daily life: "Ten minutes of feedback" (desk set, rainy night). Shots follow the reference:
wide (front, rain on the window) | claude (over her shoulder, Claude faces camera) |
maya (front close-up, hand at her chin, Claude soft in front) | screen (monitor + keyboard).
who, text with ElevenLabs v3 tags, shot, acting, pause before (s)."""
SCRIPT = [
  ('M', "[tired, flat] Claude, the client sent another video with feedback on the website.", 'wide', 'chin', 0.15),   # 0
  ('C', "[whiny, pleading] Oh, no. [sighs] Can you just watch it and give me the bullet points?", 'claude', 'look-away', 0.4),  # 1
  ('M', "[dry] It's twelve minutes long. [beat, a little smug] But I found a tool for that.", 'maya', 'chin', 0.4),     # 2
  ('C', "[curious, perking up] A tool?", 'claude', 'tilt', 0.35),                                                         # 3
  ('M', "[matter-of-fact] Video to prompt. [calm] Hold still.", 'maya', 'flat', 0.35),                                     # 4
  ('C', "[slowly, amazed] That's great. It picked up every request in order, with timestamps and his exact words.", 'screen', 'bounce', 2.2),  # 5
  ('M', "[pleased] Excellent! We're not missing a single piece of feedback this time.", 'claude', 'flat', 0.35),            # 6
  ('C', "[reading, amused] At minute four, he says, \"This clicking box.\" He's pointing at the CTA button.", 'screen', 'tilt', 0.4),  # 7
  ('M', "[deadpan] That's what he calls it.", 'maya', 'chin', 0.35),                                                       # 8
  ('C', "[reading, slowing down] And at minute nine, he says, \"I'll send a quick video with the rest.\"", 'screen', 'squint', 0.4),  # 9
  ('M', "[dread, quiet] Please tell me that's a joke.", 'maya', 'chin', 0.45),                                          # 10
  ('C', "[small, sheepish, hesitant] ...There's a part two.", 'claude', 'look-away', 0.5),                                  # 11
  ('M', "[exasperated] I thought that was all of it!", 'wide', 'surprised', 0.35),                                         # 12
]
CAPTIONS = {1: "Oh, no. Can you just watch it and give me the bullet points?", 2: "It's 12 minutes long. But I found a tool for that.",
            4: "Video to prompt. Hold still."}
STABILITY = {}

# ---- set: standard desk, rainy night ----
# clean desk like the reference: big monitor turned to camera, keyboard in front of her,
# mug on the paper with the sticky note, Claude front-right by her hand; no lamp or plant
DESK_LAYOUT = {
  "Monitor":     ((-0.15, 0.08), 58, 1.12),     # on her right, clear of her elbow, facing her
  "Keyboard":    ((0.38, -0.06), 0, None),      # straight in front of her
  "Mug":         ((0.15, -0.22), None, None),   # front-left, on the paper
  "StickyNotes": ((0.21, -0.27), None, None),
  "Mascot_Root": ((0.57, -0.19), None, None),   # front-right, by her raised hand
}
DESK_DROP = {}                                 # full stand + base on the desk (reference)
MONITOR_LIGHT = (32, (0.85, 0.92, 1.0), (0.42, 0.50, 1.40))   # cool screen light on her face
LIGHT_COLORS = {"Rim_WindowPurple": (0.55, 0.65, 1.0)}           # rainy blue rim, less purple
MONITOR_MODEL = "reference"                     # slim bezel + chin, deep back, short neck, flat base
SITE_X = 360
PROP_COLORS = {"M_MonitorPlastic": (0.012, 0.012, 0.016), "M_Keycaps": (0.05, 0.06, 0.09), "M_KeycapsAccent": (0.08, 0.09, 0.13), "M_KeyboardBase": (0.03, 0.035, 0.05)}
DESK_HIDE = ["DeskLamp", "Plant"]
EXPOSURE = -1.05
SCREEN_GLOW = 8.0             # bright, glowing monitor (reference)
CHIN_STYLE = "cheek"            # reference pose: forearm up on its elbow, fist against her cheek
CHEEK_TARGET = (0.16, -0.26, 1.21)
CHIN_HOLD = True                # hand stays up through Claude's replies
MASCOT_ROT_Z = -19               # Claude faces his close-up camera (low, from the right: her arm fills the upper left)
RAIN = True
SKY_STOPS = [(0.40, (0.030, 0.040, 0.065)), (0.62, (0.022, 0.030, 0.052)), (0.86, (0.012, 0.016, 0.030))]
CUT_EARLY = {5: 2.0}          # the screen shot opens while the tool is still running
SCREEN = [
  (0, 0.0, "site"),
  (4, 1.35, ("terminal", 1.9)),
  (5, 1.1, ("list", 0, -1)),
  (7, 0.2, ("list", 4, 4)),
  (9, 0.4, ("list", 6, 7)),
]
FEEDBACK = [
  ("FB-001", "Bigger hero heading", "00:41", "Can the headline be bigger? It should really pop.", None),
  ("FB-002", "Warmer colours", "01:22", "Less grey. More... sunny.", None),
  ("FB-003", "Move reviews up", "02:05", "People should see the stars first.", None),
  ("FB-004", "New hero photo", "03:10", "The flowers look a bit sad.", None),
  ("FB-005", "\"This clicking box\"", "04:12", "Can this clicking box be orange?", "On screen: he points at the CTA button."),
  ("FB-006", "Footer phone number", "05:31", "Put our number at the bottom too.", None),
  ("FB-014", "Contact form", "08:47", "Make the form shorter. Nobody reads.", None),
  ("UNCLEAR-001", "More feedback coming", "09:03", "I'll send a quick video with the rest.", None),
]
# shot cameras: (loc, target, lens, f-stop); Cam_Screen is new for this episode
CAMS = {
  "Cam_Wide":   ((0.26, -1.52, 1.22), (0.26, 0.30, 1.11), 32, 2.8),
  "Cam_Human":  ((0.36, -0.78, 1.33), (0.43, 0.50, 1.27), 36, 2.0),
  "Cam_Mascot": ((0.20, -1.15, 0.95), (0.565, -0.15, 0.92), 58, 1.4),
}
EXTRA_CAMS = {
  "Cam_Screen": "auto",
}
CAM_MOVES = [(12, "Cam_Wide", 25, 24)]   # ending: wider shot of the whole desk (reference)
