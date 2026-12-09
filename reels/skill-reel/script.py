"""Classroom lesson: "Explain a skill like I'm five" (render with --set classroom).
Shot pattern, camera moves and board build follow the user's reference reel (Claude_Skill.mp4),
with our own set, sky and characters. who, text with ElevenLabs v3 tags, shot, acting, pause before (s)[, cut length]."""
SCRIPT = [   # delivery tags from the user (matched to the reference reel's voice modulation)
  ('M', "[playful, teasing] Claude, explain a skill like I'm five.", 'wide', 'thinking', 0.15),                                   # 0
  ('C', "[bright, fast, eager] Easy. It's a reusable folder of instructions and scripts that I load on demand whenever you ask", 'board', 'bounce', 0.35, 4.14),  # 1 cut right after "on demand" (word timings: demand ends 4.12 s)
  ('M', "[impatient, cutting in] No, simpler.", 'wide', 'flat', -0.05),                                                         # 2 (cuts in)
  ('C', "[slower, gentle, storytelling] Okay. I'm a chef. I can make almost anything, but I don't know your grandma's apple pie recipe.", 'board', 'tilt', 0.35),  # 3
  ('C', "[slightly sheepish, low] So every time, you explain it from the start.", 'board', 'tilt', 0.25),                       # 4
  ('M', "[dry, knowing] Exactly.", 'board', 'flat', 0.25),                                                                      # 5
  ('C', "[warm, lifting] So you write it on a card once [soft, low] and put it in my recipe box.", 'board', 'bounce', 0.3),      # 6
  ('M', "[curious, rising] And next time?", 'board', 'thinking', 0.3),                                                          # 7
  ('C', "[flat, steady] You say, \"Apple pie.\" I pull the card and follow it.", 'board', 'bounce', 0.3),                     # 8
  ('C', "[quiet, a beat of reveal] The card is a skill.", 'claude', 'tilt', 0.35),                                              # 9
  ('M', "[curious, skeptical] Do you read every card every time?", 'maya', 'thinking', 0.4),                                    # 10
  ('C', "[short, firm] No, [low, calm] just the labels. I only open the one I need.", 'board', 'bounce', 0.35),                  # 11
  ('M', "[genuinely curious, rising] And if I don't have a card?", 'maya2', 'thinking', 0.4),                                   # 12
  ('C', "[brisk, upbeat] Borrow one. People share theirs for free.", 'board', 'bounce', 0.35),                                   # 13
  ('M', "[excited, then thoughtful] Like Anti-Slop Copywriting. Is there one for dealing with clients?", 'maya', 'surprised', 0.4),  # 14
  ('C', "[flat, low, grim] I looked. Nobody's shared one.", 'claude', 'look-away', 0.45),                                        # 15
  ('M', "[short, curious, rising] Why not?", 'wide', 'thinking', 0.4),                                                          # 16
  ('C', "[quiet, musing] ...Nobody's figured it out.", 'wide', 'look-away', 0.55),                                              # 17
]
CAPTIONS = {1: "Easy. It's a reusable folder of instructions and scripts that I load on demand—"}
STABILITY = {}

# Whiteboard plan (classroom_board in animate.py). Title is up from the first frame.
BOARD = [
  (0, -2.0, "title", "What is a Claude Skill?"),
  (1, 1.4, "write", "w_folder", "folder of instructions", (0.06, 0.265), "blue", 84),
  (2, 0.10, "strike", "w_folder"),
  (3, 1.0, "draw", "me", "stick", (0.11, 0.55), 105, "black"),
  (3, 2.2, "write", "w_me", "ME", (0.075, 0.71), "black", 60),
  (4, 0.6, "write", "w_again", "explain... again... again", (0.25, 0.40), "red", 66),
  (6, 0.8, "draw", "card", "card", (0.40, 0.55), 70, "blue"),
  (6, 2.0, "arrow", "a_box", (0.48, 0.55), (0.62, 0.55), "black"),
  (6, 2.6, "draw", "box", "box", (0.74, 0.55), 92, "black"),
  (6, 3.2, "write", "w_box", "recipe box", (0.655, 0.72), "black", 56),
  (8, 1.6, "arrow", "a_back", (0.64, 0.80), (0.20, 0.80), "green"),
  (8, 2.6, "write", "w_skill", "card = skill", (0.06, 0.90), "green", 76),   # written before his close-up, so he faces camera on "The card is a skill."
  (11, 0.8, "write", "w_labels", "labels only", (0.66, 0.36), "blue", 60),
  (13, 1.0, "write", "w_free", "free cards", (0.70, 0.90), "green", 66),
  (14, 1.2, "write", "w_slop", "anti-slop", (0.40, 0.90), "blue", 62),
  (17, 0.4, "write", "w_cli", "clients ???", (0.69, 0.97), "red", 62),
]

# Camera moves like the reference: one long, slow push-in on the board across lines 3-8 (one continuous
# shot, no lens jumps between lines); the last two lines pull back to the wide.
import json as _json, os as _os
_L = _json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "lines.json")))["lines"]
_t0, _t1 = _L[3]["t"], _L[9]["t"]
_lens = lambda i: 35 * (1.0 + 0.10 * (_L[i]["t"] - _t0) / (_t1 - _t0))
CAM_MOVES = [(i, "Cam_SkBoard", _lens(i), _lens(i + 1)) for i in range(3, 9)] + [
  (16, "Cam_SkWide", 36 * 1.0, 36 * 0.92), (17, "Cam_SkWide", 36 * 0.92, 36 * 0.74)]

# New angles for this episode, built from the reference (not the set's standard cameras):
# shot: (camera, location, look-at, lens, f-stop, focus)
CAMS = {
  "wide":   ("Cam_SkWide",   (0.0, -3.6, 1.40), (-0.05, 0.20, 1.48), 36, 8.0, (0.20, -0.02, 1.20)),   # frontal, far back: board high-left, Claude on books, Maya small at right (matches reference)
  "board":  ("Cam_SkBoard",  (-0.65, -2.60, 1.30), (-0.12, 0.45, 1.62), 35, 6.0, (-0.10, 0.55, 1.80)),  # from in front of Claude: board big, Claude bottom-left, Maya small at the right edge facing the board
  "claude": ("Cam_SkClaude", (-0.45, -0.95, 0.99), (-0.60, -0.04, 1.14), 42, 2.2, "Mascot_FocusTarget"),  # low close on Claude + books, pointer up-right to the board
  "maya":   ("Cam_SkMaya",   (0.66, -1.18, 1.25), (0.575, -0.02, 1.31), 29, 2.8, "Human_FocusTarget"),  # eye-level 3/4 close, shelf behind
  "maya2":  ("Cam_SkMaya2",  (0.72, -1.00, 0.98), (0.56, -0.02, 1.36), 28, 2.8, "Human_FocusTarget"), # low, more side-on, looking up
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
