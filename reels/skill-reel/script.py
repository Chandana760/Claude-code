"""Classroom lesson: "Explain a skill like I'm five" (render with --set classroom).
Shot pattern, camera moves and board build follow the user's reference reel (Claude_Skill.mp4),
with our own set, sky and characters. who, text with ElevenLabs v3 tags, shot, acting, pause before (s)[, cut length]."""
SCRIPT = [   # delivery after the user's notes + the reference's pacing (tight ~0.3 s turns, Claude's story in one flow)
  ('M', "[playful, teasing, sing-song] Claude... explain a skill like I'm five.", 'wide', 'thinking', 0.15),                     # 0
  ('C', "[excited, fast, rapid-fire, eager to impress] Easy! It's a reusable folder of instructions and scripts that I load on demand whenever you ask for it", 'board', 'bounce', 0.25, 4.74),  # 1 cut right after "demand" (STT: demand ends 4.70 s, lead trim 0.02 s)
  ('M', "[impatient, cutting in] No. Simpler.", 'wide', 'flat', -0.08),                                                        # 2 talks over his last syllable
  ('C', "[settling in, patient, like starting a bedtime story] Okay... [warm, storytelling] I'm a chef. I can make almost anything, but I don't know your grandma's apple pie recipe.", 'board', 'tilt', 0.3),  # 3
  ('C', "[low, sheepish, stressing it] So EVERY time... you explain it from the start.", 'board', 'tilt', 0.15),               # 4
  ('M', "[dry, knowing, deadpan] Exactly.", 'board', 'flat', 0.25),                                                             # 5
  ('C', "[warm, simple, matter-of-fact] Instead, you write it on a card... [emphasizes] once... [softer, quick] and put it in my recipe box.", 'board', 'bounce', 0.25),  # 6 (take sped up 15%, pitch kept)
  ('M', "[intrigued, okay then what, rising] And next time?", 'board', 'thinking', 0.25),                                       # 7
  ('C', "[matter-of-fact, steady, confident] You say, \"Apple pie.\" I pull the card... and follow it.", 'board', 'bounce', 0.25),  # 8
  ('C', "[quiet, slow, a beat of reveal] The card... is a skill.", 'board', 'tilt', 0.3),                                       # 9
  ('M', "[curious, skeptical] Do you read every card... every time?", 'maya', 'thinking', 0.35),                                # 10
  ('C', "[short, firm] No. [low, calm] Just the labels. I only open the one I need.", 'board', 'bounce', 0.3),                   # 11
  ('M', "[genuinely curious, rising] And if I don't have a card?", 'maya2', 'thinking', 0.35),                                  # 12
  ('C', "[brisk, upbeat, cheerful] Borrow one! People share theirs for free.", 'board', 'bounce', 0.3),                          # 13
  ('M', "[excited] Like Anti-Slop Copywriting! [thoughtful, slower] Is there one for dealing with clients?", 'maya', 'surprised', 0.35),  # 14
  ('C', "[flat, low, grim, deadpan] I looked. Nobody's shared one.", 'claude', 'look-away', 0.4),                                # 15
  ('M', "[short, curious, rising] Why not?", 'wide', 'thinking', 0.35),                                                         # 16
  ('C', "[quiet, musing, slow] ...Nobody's figured it out.", 'wide', 'look-away', 0.6),                                         # 17
]
# lines 0 2 4 9-13 15-17 (and the 2nd half of 14) are the reference's own readings re-voiced in our voices
# (ElevenLabs speech-to-speech), so they carry its exact modulation; keep their natural pauses
STS_LINES = (0, 2, 4, 9, 10, 11, 12, 13, 15, 16, 17)
MAX_GAP = {'default': 0.30, 3: 0.45, 6: 0.5, 14: 0.45, **{i: 0.9 for i in STS_LINES}}
CUT_AFTER = {1: 'demand'}      # reference pacing: short beats; a bigger one after "Okay..."
LEVEL = {0: 0.7, 2: -2.0, 4: -0.7, 9: 0.2, 10: -0.7, 11: 0.2, 12: -1.6, 13: 1.8, 15: 0.6, 16: 0.0, 17: -3.9}   # dB, from the reference's own readings
STABILITY = {i: 0.0 for i in range(18)}   # v3 "Creative": most expressive reads
# bigger, straight-on board like the reference (bold rounded title); classroom default stays for other reels

CAPTIONS = {0: "Claude, explain a skill like I'm five.",
            1: "Easy! It's a reusable folder of instructions and scripts that I load on demand—",
            3: "Okay. I'm a chef. I can make almost anything, but I don't know your grandma's apple pie recipe.",
            4: "So every time, you explain it from the start.",
            6: "Instead, you write it on a card once and put it in my recipe box.",
            8: "You say, \"Apple pie.\" I pull the card and follow it.",
            9: "The card is a skill.",
            10: "Do you read every card every time?",
            17: "Nobody's figured it out."}

# Claude points up-right at the recipe box in his close-up "I looked..." (reference)
POINTER_AT = [(15, -0.3, (0.71, 0.55))]

# Whiteboard plan (classroom_board in animate.py), laid out like the reference board: small neat marker
# writing with lots of white space. Every item starts on the word it belongs to (word times from the takes'
# STT), and Claude's pointer goes to each item as it is written.
SET_ENV = {"CLASS_BOARD_TITLE_SIZE": "74", "CLASS_PODIUM": "-0.85,-0.04", "CLASS_CLAUDE_YAW": "30"}   # Claude beside the board's left edge (reference)
BOARD_PEN, BOARD_TEXT_WEIGHT = 7, 2
CLAUDE_BOARD_TURN_DEG = 10        # reference: he faces Maya / the camera and turns only lightly to the board as it's written
POINTER_REACH = 0.97          # stick telescopes so its tip sits on each item (reference)
BOARD = [   # texture 1525 x 990 px
  (0, -2.0, "title", "What is a Claude Skill?"),
  (1, 1.00, "write", "w_folder", "reusable folder of instructions", (0.08, 0.25), "blue", 46),   # starts on "reusable"
  (2, 0.12, "strike", "w_folder"),                                                          # "No"
  (3, 1.00, "draw", "me", "stick", (0.115, 0.49), 80, "black"),                             # "I'm a chef"
  (3, 1.45, "write", "w_me", "ME", (0.096, 0.635), "black", 44),
  (4, 1.22, "write", "w_again", "explain... again... again.", (0.27, 0.39), "red", 40),     # "explain"
  (6, 1.42, "draw", "card", "card", (0.39, 0.55), 64, "blue"),                              # "card"
  (6, 3.30, "arrow", "a_box", (0.455, 0.55), (0.565, 0.55), "black"),                        # "put it in"
  (6, 3.80, "draw", "box", "rect", (0.71, 0.55), 180, "black"),                             # "recipe box"
  (6, 4.20, "write", "w_box", "recipe box", (0.645, 0.485), "black", 34),
  (8, 1.60, "arrow", "a_back", (0.58, 0.72), (0.19, 0.72), "green"),                        # "pull the card"
  (9, 0.18, "write", "w_skill", "card = skill", (0.07, 0.82), "blue", 46),                  # as he says "card ... is a skill"
  (11, 0.90, "draw", "labels", "lines", (0.71, 0.585), 120, "green"),                       # "labels": lines inside the box
  (13, 1.30, "write", "w_free", "free cards", (0.655, 0.755), "green", 42),                 # "share theirs for free"
  (14, 0.40, "write", "w_slop", "anti-slop", (0.37, 0.845), "blue", 42),                    # "Anti-Slop"
  (17, 0.05, "write", "w_cli", "clients: ???", (0.64, 0.86), "red", 42),                    # comes in at the end (reference)
]

# Camera moves like the reference: one long, slow push-in on the board across lines 3-8 (one continuous
# shot, no lens jumps between lines); the last two lines pull back to the wide.
import json as _json, os as _os
_L = _json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "lines.json")))["lines"]
_t0, _t1 = _L[3]["t"], _L[9]["t"]
_lens = lambda i: 33 * (1.0 + 0.10 * (_L[i]["t"] - _t0) / (_t1 - _t0))
CAM_MOVES = [(i, "Cam_SkBoard", _lens(i), _lens(i + 1)) for i in range(3, 10)] + [
  (1, "Cam_SkBoard", 33, 35), (11, "Cam_SkBoard", 33, 34), (13, "Cam_SkBoard", 33, 37),   # reference: gentle push on the first board shot, near-still on labels, clear push in on "free cards"
  (10, "Cam_SkMaya", 29, 31), (12, "Cam_SkMaya2", 30, 32), (14, "Cam_SkMaya", 29, 31),   # slow push in on her close-ups (reference)
  (16, "Cam_SkWide", 38 * 1.0, 38 * 0.92), (17, "Cam_SkWide", 38 * 0.92, 38 * 0.74)]

# New angles for this episode, built from the reference (not the set's standard cameras):
# shot: (camera, location, look-at, lens, f-stop, focus)
CAMS = {
  "wide":   ("Cam_SkWide",   (-0.05, -3.6, 1.50), (-0.12, 0.20, 1.74), 38, 8.0, (0.20, -0.02, 1.20)),   # frontal, far back: board high-left, Claude on books, Maya small at right (matches reference)
  "board":  ("Cam_SkBoard",  (-0.60, -2.85, 1.40), (-0.25, 0.45, 1.80), 33, 6.0, (-0.20, 0.55, 1.98)),  # from in front of Claude: board big, Claude bottom-left, Maya small at the right edge facing the board
  "claude": ("Cam_SkClaude", (-1.05, -1.79, 1.07), (-0.81, -0.04, 1.05), 85, 2.8, "Mascot_FocusTarget"),  # eye-level, front-on close (reference): Claude + books, long lens keeps the board above the caption
  "maya":   ("Cam_SkMaya",   (0.40, -1.34, 1.30), (0.57, -0.10, 1.18), 29, 2.0, "Human_FocusTarget"),  # reference close: eye level, in front of her a little to her left; she looks screen-left at Claude, board soft top-left
  "maya2":  ("Cam_SkMaya2",  (0.68, -1.24, 1.12), (0.55, -0.05, 1.22), 30, 2.0, "Human_FocusTarget"), # reference: lower and more from her side, her face turned toward Claude
}

# Where she looks (reference): at Claude on her lines (head turned left toward him, eyes left);
# "And if I don't have a card?" looks up-left. +z turns her head toward Claude, -x tips it up.
HEAD_LINE_ROT = {0: (0.0, 0.0, 0.35), 2: (0.0, 0.0, 0.35), 10: (0.03, 0.0, 0.38), 12: (-0.10, 0.0, 0.32),
                 14: (0.02, 0.0, 0.36), 15: (0.0, 0.0, 0.30), 16: (0.0, 0.0, 0.35), 17: (0.0, 0.0, 0.35)}
PUPIL_LINE = {10: (-0.22, 0.0), 12: (-0.18, 0.12), 14: (-0.22, 0.0)}
# While Claude explains at the board she turns her head left and looks up at the board (reference shots 2, 4, 7, 9)
HEAD_SHOT_ROT = {"board": (-0.10, 0.0, -0.28)}   # head turned to the board on her left (in this rig -z turns her toward it)
for _i in (1, 3, 4, 5, 6, 7, 8, 11, 13):
    PUPIL_LINE[_i] = (-0.30, 0.16)
EXPOSURE = -1.65   # set default -1.4; a quarter stop darker matches the reference night mood (not dull)
