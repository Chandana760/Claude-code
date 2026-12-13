"""Classroom lesson: "What's MCP?" (render with --set classroom).
The user's script, staged like the user's reference reel (Whats_MCP.mp4): the same angles, poses, camera moves
and board style on our classroom set with our Maya and boxy Claude. Lines the reference has are shot exactly
like the reference; new lines use the same shots in the reference's rhythm (her questions and reactions on the
wide or her close-ups, Claude's explaining on the board shot, his short answers in his close-up).
voices.py makes the voices + lines.json (with every word's time), so board items land on their words."""
import json as _json, os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
try:
    _L = _json.load(open(_os.path.join(_HERE, "lines.json")))["lines"]
except Exception:
    _L = []

# who, text (ElevenLabs v3 delivery tags), shot, acting
SCRIPT = [
  ('M', "Claude, explain MCP like I'm five.", 'wide', 'thinking'),                                         # 0  ref reading
  ('C', "Easy. It's a protocol that—", 'board', 'bounce'),                                                 # 1  ref reading
  ('M', "No. Simpler.", 'wide', 'flat'),                                                                   # 2  ref reading
  ('C', "[quick, eager, explaining fast] It lets AI connect to apps through a ser—", 'board', 'bounce'),   # 3
  ('M', "I'm five.", 'wide', 'flat'),                                                                      # 4  ref reading
  ('C', "[hopeful, a little sheepish] Can I say connector?", 'claude', 'tilt'),                            # 5
  ('M', "No.", 'maya', 'flat'),                                                                            # 6  ref reading
  ('C', "[confidently] Okay! [cheerfully] Charging cables. [warmly] Remember when every device came with its own charger?", 'board', 'tilt'),   # 7 (silent beat on Claude before it, like the reference)
  ('M', "[laughs, relatable] Yeah, the struggle was real!", 'wide', 'thinking'),                           # 8
  ('C', "[upbeat, bright, clear] Exactly! Now one USB-C cable works across so many different devices.", 'board', 'bounce'), # 9
  ('M', "[agreeing, smiling, relaxed] Oh yeah, totally. Much easier.", 'wide', 'flat'),                                             # 10
  ('C', "[warm, clear, explaining] I'm the device. MCP is the common connection, and your apps are the ports: calendar, messages, notes. If an app supports it, I can plug in and use it.", 'board', 'bounce'),   # 11
  ('M', "That's actually good.", 'maya', 'thinking'),                                                      # 12 ref reading
  ('C', "[matter-of-fact] The app side is called an MCP server.", 'wide', 'bounce'),                       # 13
  ('M', "[curious] What does the server do?", 'maya', 'thinking'),                                         # 14
  ('C', "[simple, helpful] It fetches the data I ask for from the app.", 'board', 'bounce'),               # 15
  ('M', "[curious, leaning in] Like what kind of data?", 'wide', 'thinking'),                              # 16
  ('C', "[confident, listing] For example, your campaign numbers, engagement metrics, analytics data.", 'board', 'bounce'),   # 17
  ('M', "[excited, hopeful] So, you can work with my marketing tools too?", 'maya2', 'thinking'),          # 18
  ('C', "[cheerful, confident] If they're connected, yes!", 'claude', 'bounce'),                           # 19
  ('M', "[casual, lightly curious, half statement with a small rise at the end] You can also read my emails now?", 'maya2', 'thinking'),                        # 20
  ('C', "If you plug me in.", 'claude', 'tilt'),                                                           # 21 ref reading
  ('M', "[panicked, fast, pleading] Can you unsend the newsletter I just sent to the entire database instead of the test list?", 'maya2', 'surprised'),   # 22
  ('C', "No cable fixes that.", 'claude_end', 'look-away'),                                                # 23 ref reading
]
CAPTIONS = {
  0: "Claude, explain MCP like I'm five.", 1: "Easy. It's a protocol that—", 2: "No. Simpler.",
  3: "It lets AI connect to apps through a ser—", 4: "I'm five.", 5: "Can I say connector?", 6: "No.",
  7: "Okay. Charging cables. Remember when every device came with its own charger?",
  8: "Yeah, the struggle was real!", 9: "Exactly! Now one USB-C cable works across so many different devices.",
  10: "Much easier.",
  11: "I'm the device. MCP is the common connection, and your apps are the ports: calendar, messages, notes. If an app supports it, I can plug in and use it.",
  12: "That's actually good.", 13: "The app side is called an MCP server.", 14: "What does the server do?",
  15: "It fetches the data I ask for from the app.", 16: "Like what kind of data?",
  17: "For example, your campaign numbers, engagement metrics, analytics data.",
  18: "So, you can work with my marketing tools too?", 19: "If they're connected, yes!",
  20: "You can also read my emails now?", 21: "If you plug me in.",
  22: "Can you unsend the newsletter I just sent to the entire database instead of the test list?",
  23: "No cable fixes that.",
}

# Voices (voices.py): lines whose words the reference already has are its own readings re-voiced in our voices
REF_AUDIO = "ref_audio.wav"
REF_SPANS = {0: (0.34, 3.66), 1: (3.86, 5.53), 2: (5.56, 7.05), 4: (10.38, 11.60), 6: (14.40, 15.08),
             12: (39.83, 41.60), 21: (59.37, 60.50), 23: (64.40, 66.78)}
STABILITY, TAKE, LEVEL = {}, {}, {}
MAXGAP = {i: 0.6 for i in REF_SPANS}          # the reference's own pauses inside its lines stay
MAXGAP.update({7: 0.6, 10: 0.6, 20: 0.6, 22: 0.6})   # keep these takes' own pauses
STRETCH = {20: 0.9, 22: 0.85}
GAPS = {7: {0: 0.79, 2: 0.683}}   # line 7 un-stretched (the stretch sounded robotic); slower pace from real pauses instead   # user: these were too fast -> slower pace, same pitch and modulation
# reference rhythm: tight turns, her "No. Simpler." / "I'm five." cut him off, a beat before the punchline
PAUSE = {0: 0.40, 2: -0.05, 4: 0.0, 7: 1.55, 9: 0.25, 10: 0.3, 11: 0.408, 23: 1.0}   # 9-11: longer USB-C line + new "Much easier." fit the same span; everything after stays where it was
TAIL = 1.6
CUT_IN_WORD = {3: ("ser", 0.13)}
KEEP_FROM = {10: "much"}   # "Much easier." voiced after a lead-in ("Oh yeah, totally.") so it lands as a natural agreeing reply; only "Much easier." is kept   # "through a ser—": cut off mid-word, she cuts in (reference)

# Silent beat on Claude after "No." (reference)
INSERT_SHOTS = {7: ("claude", 1.25)}

# same classroom set and set-up as the skill reel (Claude on his book stack at the board's left edge)
SET_ENV = {"CLASS_BOARD_TITLE_SIZE": "98", "CLASS_PODIUM": "-0.85,-0.04", "CLASS_CLAUDE_YAW": "30"}
BOARD_PEN, BOARD_TEXT_WEIGHT = 11, 2
BOARD_WIPE_KEEPS_TITLE = True    # reference: "What's MCP?" stays up when the board is cleared
CLAUDE_BOARD_TURN_DEG = 10        # faces Maya / camera, turns only lightly to the board as it's written
POINTER_REACH = 0.97              # stick tip sits on each item as it's written (reference)
EXPOSURE = -1.65


def W(i, word, nth=0, default=0.5):
    """time of a word inside line i (from the take's speech-to-text), so board items start on their word"""
    if i >= len(_L):
        return default
    hits = [w["s"] for w in _L[i].get("words", []) if w["w"].lower().strip(".,!?:—-").startswith(word.lower())]
    return hits[nth] if len(hits) > nth else default


# Board, laid out like the reference's (texture ~1528 x 990 px; (u, v) of the board face)
BOARD = [
  (0, -2.0, "title", "What's MCP?"),
  (1, W(1, "protocol"), "write", "w_proto", "protocol", (0.10, 0.24), "blue", 70),
  (2, W(2, "no", default=0.05), "strike", "w_proto"),
  (3, W(3, "ser", default=2.0), "write", "w_server0", "server", (0.62, 0.24), "blue", 70),
  (4, 0.05, "strike", "w_server0"),
  (7, W(7, "charging"), "wipe",),                                                       # "Charging cables": clean board
  (7, W(7, "every"), "draw", "ph1", "phone", (0.089, 0.36), 104, "black"),              # every device with its own plug
  (7, W(7, "device"), "draw", "ph2", "phone_thin", (0.21, 0.36), 104, "black"),
  (7, W(7, "own"), "draw", "ph3", "phone_sq", (0.33, 0.36), 104, "black"),
  (8, W(8, "struggle"), "draw", "cables", "tangle", (0.21, 0.78), 222, "black"),       # the struggle: tangle of cables
  (9, W(9, "usb"), "write", "w_usbc", "USB-C", (0.05, 0.94), "green", 70),
  (9, W(9, "devices"), "draw", "ok", "check", (0.205, 0.935), 26, "green"),
  (11, W(11, "device"), "draw", "cbox", "rect_tall", (0.573, 0.385), 140, "black"),     # "I'm the device"
  (11, W(11, "device") + 0.25, "write", "w_claude", "Claude", (0.508, 0.385), "black", 64),
  (11, W(11, "mcp"), "write", "w_mcp", "MCP", (0.67, 0.655), "red", 70),                # "MCP is the common connection"
  (11, W(11, "connection") - 0.2, "arrow", "f1", (0.642, 0.385), (0.785, 0.27), "red", False),
  (11, W(11, "connection") + 0.05, "arrow", "f2", (0.642, 0.385), (0.785, 0.39), "red", False),
  (11, W(11, "connection") + 0.30, "arrow", "f3", (0.642, 0.385), (0.81, 0.505), "red", False),
  (11, W(11, "calendar"), "write", "w_cal", "Calendar", (0.79, 0.256), "black", 70),
  (11, W(11, "messages"), "write", "w_msg", "Messages", (0.79, 0.39), "black", 70),
  (11, W(11, "notes"), "write", "w_notes", "Notes", (0.815, 0.518), "black", 70),
  (13, W(13, "server"), "write", "w_server", "server", (0.815, 0.645), "green", 70),     # "an MCP server"
  (15, W(15, "fetches"), "arrow", "a_data", (0.92, 0.75), (0.56, 0.75), "green"),        # fetches the data back to Claude
  (15, W(15, "data"), "write", "w_data", "data", (0.66, 0.81), "green", 60),
  (17, W(17, "campaign"), "write", "w_camp", "campaigns", (0.40, 0.94), "blue", 54),
  (17, W(17, "engagement"), "write", "w_eng", "engagement", (0.60, 0.94), "blue", 54),
  (17, W(17, "analytics"), "write", "w_ana", "analytics", (0.82, 0.94), "blue", 54),
]

# Cameras solved from the reference frames: shot: (camera, location, look-at, lens, f-stop, focus)
CAMS = {
  "wide":   ("Cam_McWide",   (0.201, -3.456, 2.743), (0.116, -1.541, 2.173), 33.9, 8.0, (0.20, -0.02, 1.20)),   # elevated, board big top-left, Claude on his books, Maya right
  "board":  ("Cam_McBoard",  (-0.497, -1.848, 1.769), (-0.215, 0.144, 1.711), 22.0, 6.0, (-0.20, 0.55, 1.98)),   # board fills the top, Claude under its left side, Maya at the right edge
  "claude": ("Cam_McClaude", (-0.25, -1.75, 1.20), (-0.817, -0.147, 1.20), 72, 2.8, "Mascot_FocusTarget"),       # straight on, board leg right behind him, stick up-right
  "claude_end": ("Cam_McClaudeEnd", (-0.25, -1.75, 1.20), (-0.817, -0.147, 1.20), 72, 2.8, "Mascot_FocusTarget"),  # same close-up, slow pull back to the whole stack + mug
  "maya":   ("Cam_McMaya",   (-0.038, -2.004, 1.679), (0.507, -0.131, 1.305), 61.8, 2.0, "Human_FocusTarget"),   # front-left, a little above: face big, board corner top-left
  "maya2":  ("Cam_McMaya2",  (-0.038, -2.004, 1.679), (0.507, -0.131, 1.305), 61.8, 2.0, "Human_FocusTarget"),
}

# Claude square to the camera in his close-ups (reference)
MASCOT_SHOT_ROT = {"claude": 19, "claude_end": 19}
MASCOT_SHOT_ROT_ABS = True

# Camera moves measured from the reference: wides push in, board shots push in (long ones more),
# her close-ups pull back slowly, Claude's close-up holds still, the last shot pulls back to the stack.
_MOVE = {"wide": 1.05, "board": 1.03, "maya": 0.93, "maya2": 0.92, "claude": 1.0, "claude_end": 0.75}
_SEGS = []
for _i, _l in enumerate(_L):
    if _i in INSERT_SHOTS:
        _SEGS.append(INSERT_SHOTS[_i][0])
    _SEGS.append(_l["shot"])
CAM_MOVES = [(k, CAMS[s][0], CAMS[s][3], CAMS[s][3] * _MOVE[s]) for k, s in enumerate(_SEGS)]

# Where she looks (reference): at Claude on her lines, up at the board while he explains
HEAD_LINE_ROT, PUPIL_LINE = {}, {}
for _i, (_who, _t, _shot, _a) in enumerate(SCRIPT):
    if _who == "M":
        HEAD_LINE_ROT[_i] = (0.03, 0.0, 0.38) if _shot.startswith("maya") else (0.0, 0.0, 0.35)
        if _shot.startswith("maya"):
            PUPIL_LINE[_i] = (-0.22, 0.0)
    elif _shot == "board":
        PUPIL_LINE[_i] = (-0.30, 0.16)
HEAD_LINE_ROT[8] = (-0.08, 0.0, 0.0)      # "the struggle was real": looks up at the board drawing (reference)
HEAD_SHOT_ROT = {"board": (-0.10, 0.0, -0.28)}
