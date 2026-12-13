"""Classroom lesson: "What's MCP?" (render with --set classroom).
Shots, angles, poses, camera moves and the board build copy the user's reference reel (Whats_MCP.mp4)
shot for shot, on our classroom set with our Maya and boxy Claude.
Timeline (lines.json) comes from make_lines.py: every cut and line sits where the reference has it.
The dialogue there is the reference's, only as a timing guide until the user's script arrives."""
import json as _json, os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_L = _json.load(open(_os.path.join(_HERE, "lines.json")))["lines"]

CUT_EARLY = {int(k): v for k, v in _json.load(open(_os.path.join(_HERE, "cut_early.json"))).items()}

# same classroom set and set-up as the skill reel (Claude on his book stack at the board's left edge)
SET_ENV = {"CLASS_BOARD_TITLE_SIZE": "98", "CLASS_PODIUM": "-0.85,-0.04", "CLASS_CLAUDE_YAW": "30"}
BOARD_PEN, BOARD_TEXT_WEIGHT = 11, 2
BOARD_WIPE_KEEPS_TITLE = True    # reference: "What's MCP?" stays up when the board is cleared
CLAUDE_BOARD_TURN_DEG = 10        # faces Maya / camera, turns only lightly to the board as it's written
POINTER_REACH = 0.97              # stick tip sits on each item as it's written (reference)
EXPOSURE = -1.65

# Board, laid out like the reference's (texture ~1528 x 990 px; (u, v) of the board face).
# Each item starts on the word it belongs to in the reference.
BOARD = [
  (0, -2.0, "title", "What's MCP?"),
  (1, 0.95, "write", "w_proto", "protocol", (0.10, 0.24), "blue", 70),              # "a protocol"
  (2, 0.10, "strike", "w_proto"),                                                     # "No."
  (3, 1.40, "write", "w_tools", "tool server", (0.60, 0.24), "blue", 70),           # "call tools"
  (4, 0.10, "strike", "w_tools"),                                                     # "I'm five."
  (8, 1.10, "wipe",),                                                                 # "Chargers." clean board
  (8, 2.30, "draw", "ph1", "phone", (0.089, 0.36), 104, "black"),                    # "every phone": 3 phones,
  (8, 2.70, "draw", "ph2", "phone_thin", (0.21, 0.36), 104, "black"),                #  each with its own plug
  (8, 3.10, "draw", "ph3", "phone_sq", (0.33, 0.36), 104, "black"),
  (9, 0.55, "draw", "cables", "tangle", (0.21, 0.78), 222, "black"),                 # "the drawer of cables"
  (10, 2.52, "draw", "cbox", "rect_tall", (0.573, 0.385), 140, "black"),             # "I'm the phone"
  (10, 2.75, "write", "w_claude", "Claude", (0.508, 0.385), "black", 64),
  (10, 5.02, "write", "w_cal", "Calendar", (0.79, 0.256), "black", 70),              # "Calendar."
  (10, 5.74, "write", "w_mail", "Email", (0.826, 0.39), "black", 70),                # "Email."
  (10, 6.37, "write", "w_notes", "Notes", (0.819, 0.518), "black", 70),              # "Notes."
  (12, 0.30, "write", "w_mcp", "MCP", (0.67, 0.655), "red", 70),                     # "MCP is the one cable"
  (12, 2.10, "arrow", "f1", (0.642, 0.385), (0.785, 0.27), "red", False),            # "plug in": red cables fan out
  (12, 2.35, "arrow", "f2", (0.642, 0.385), (0.818, 0.39), "red", False),
  (12, 2.60, "arrow", "f3", (0.642, 0.385), (0.812, 0.505), "red", False),
  (14, 1.80, "write", "w_server", "server", (0.815, 0.645), "green", 70),            # "an MCP server"
  (14, 2.85, "write", "w_client", "client", (0.516, 0.603), "green", 70),            # "I'm the client"
  (16, 0.80, "write", "w_api", "API = own socket", (0.044, 0.944), "blue", 70),      # "each app's own socket"
  (16, 5.00, "write", "w_shape", "MCP = one shape", (0.568, 0.944), "red", 70),      # "all the same shape"
]

# Cameras built from the reference frames: shot: (camera, location, look-at, lens, f-stop, focus)
CAMS = {   # solved from the reference frames (board corners, Claude, Maya, mug positions), see fit notes in README
  "wide":   ("Cam_McWide",   (0.201, -3.456, 2.743), (0.116, -1.541, 2.173), 33.9, 8.0, (0.20, -0.02, 1.20)),   # elevated, board big top-left, Claude on his books, Maya right
  "board":  ("Cam_McBoard",  (-0.497, -1.848, 1.769), (-0.329, 0.144, 1.711), 25.3, 6.0, (-0.20, 0.55, 1.98)),   # board fills the top, Claude under its left side, Maya at the right edge
  "claude": ("Cam_McClaude", (-0.25, -1.75, 1.20), (-0.817, -0.147, 1.20), 72, 2.8, "Mascot_FocusTarget"),          # straight on, board leg right behind him, stick up-right
  "claude_end": ("Cam_McClaudeEnd", (-0.25, -1.75, 1.20), (-0.817, -0.147, 1.20), 72, 2.8, "Mascot_FocusTarget"),  # same close-up, slow pull back to the whole stack + mug
  "maya":   ("Cam_McMaya",   (-0.038, -2.004, 1.679), (0.507, -0.131, 1.236), 61.8, 2.0, "Human_FocusTarget"),   # front-left, a little above: face big, board corner top-left
  "maya2":  ("Cam_McMaya2",  (-0.038, -2.004, 1.679), (0.507, -0.131, 1.236), 61.8, 2.0, "Human_FocusTarget"),
}

# Claude square to the camera in his close-ups (reference)
MASCOT_SHOT_ROT = {"claude": 19, "claude_end": 19}
MASCOT_SHOT_ROT_ABS = True

# Camera moves measured from the reference (start->end scale of each shot, about the frame centre)
_SCALE = [1.058, 0.986, 1.041, 0.948, 1.038, 1.0, 1.032, 1.0, 1.0, 0.964, 1.081,
          0.949, 1.081, 0.926, 1.076, 0.912, 1.082, 0.925, 1.0, 0.897, 0.75]
_BASE = {k: v[3] for k, v in CAMS.items()}
CAM_MOVES = [(i, CAMS[l["shot"]][0], _BASE[l["shot"]], _BASE[l["shot"]] * s) for i, (l, s) in enumerate(zip(_L, _SCALE))]

# Where she looks (reference): at Claude on her lines, up at the board while he explains
HEAD_LINE_ROT = {0: (0.0, 0.0, 0.35), 2: (0.0, 0.0, 0.35), 4: (0.0, 0.0, 0.35), 6: (0.03, 0.0, 0.38), 9: (-0.08, 0.0, 0.0),
                 13: (0.03, 0.0, 0.38), 15: (0.02, 0.0, 0.36), 17: (0.02, 0.0, 0.36), 19: (0.04, 0.0, 0.38)}
PUPIL_LINE = {6: (-0.22, 0.0), 13: (-0.22, 0.0), 15: (-0.22, 0.0), 17: (-0.22, 0.0), 19: (-0.24, 0.05)}
HEAD_SHOT_ROT = {"board": (-0.10, 0.0, -0.28)}
for _i in (1, 3, 8, 10, 12, 16):
    PUPIL_LINE[_i] = (-0.30, 0.16)

CAPTIONS = {}   # the user's script captions go here
