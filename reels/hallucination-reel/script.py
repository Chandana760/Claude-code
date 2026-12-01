"""Classroom lesson: "Explain hallucination like I'm five" (render with --set classroom).
Shots follow reels/CLASSROOM_SHOTS.md: wide | board | claude | maya.
who, text with ElevenLabs v3 tags, shot, acting, pause before (s)."""
SCRIPT = [
  ('M', "[playful, upbeat, sing-song] Claude, explain hallucination like I'm five.", 'wide', 'thinking', 0.15),                            # 0
  ('C', "[eager, professorial, quick] Easy. It's when a language model generates plausible sounding answers that are", 'board', 'bounce', 0.35, 3.17),   # cut mid-word: "plausible soun—"     # 1
  ('M', "[cutting in, flat] No. Simpler.", 'wide', 'flat', 0.04),                                                               # 2
  ('C', "[trying again, careful, quick] It's when the output isn't grounded in facts and instead it", 'board', 'tilt', 0.35, 2.56),   # cut mid-word: "grounded in fac—"                      # 3
  ('M', "[deadpan] I'm five.", 'wide', 'flat', 0.04),                                                                           # 4
  ('C', "[hesitant, unsure, asking quietly] Can I say... wrong?", 'claude', 'tilt', 0.4),                                                            # 5
  ('M', "[snapping, emphatic] No!", 'maya', 'flat', 0.3),                                                                                   # 6
  ('C', "[warm, upbeat] Okay!", 'claude', 'bounce', 0.35),                                                                          # 7
  ('C', "[storytelling] Imagine I ask a little kid how many legs a spider has.", 'wide', 'tilt', 0.25),                       # 8
  ('C', "[playful] He doesn't know, so instead of saying, \"I don't know,\"", 'claude', 'squint', 0.25),                      # 9
  ('C', "[casually, matter-of-fact] He says, [short pause] \"Six.\"", 'board', 'tilt', 0.15),                                          # 10
  ('M', "[chuckles once] Haha. [dry, amused] It's actually eight.", 'maya', 'wink', 0.4),                                                            # 11
  ('C', "[excited, bouncy] Exactly! He made it UP. And said it like it's true!", 'claude', 'bounce', 0.35),                            # 12
  ('C', "[clear, teaching] When AI does that, it's called a hallucination.", 'board', 'tilt', 0.3),                           # 13
  ('M', "[pleasantly surprised, impressed] Okay! That's good.", 'maya', 'thinking', 0.45),                                                    # 14
  ('C', "[low, quiet, honest] I can give an answer that sounds most likely, [pause] even when I don't know.", 'claude', 'look-away', 0.4), # 15
  ('M', "[raising an eyebrow, teasing] Like when I asked you for a Google headline under 30 characters and you gave me 36?", 'maya', 'surprised', 0.4),  # 16
  ('C', "[sheepish] That's a fair example.", 'claude', 'look-away', 0.4),                                                       # 17
  ('M', "[curious] So how do I know when you're guessing?", 'maya', 'thinking', 0.4),                                          # 18
  ('C', "[helpful] Ask me for sources. And double-check important facts.", 'board', 'bounce', 0.35),                          # 19
  ('M', "[deadpan, unimpressed] So I can't just take your word for it?", 'maya', 'flat', 0.4),                                      # 20
  ('C', "[warmly] You can. [beat] Just don't take it as fact.", 'claude', 'tilt', 0.4),                                       # 21
  ('M', "[eye-roll, sarcastic sing-song] That's reassuring.", 'maya', 'flat', 0.45),                                                           # 22
  ('C', "[cheerfully] I try.", 'claude', 'bounce', 0.4),                                                                        # 23
]
CAPTIONS = {5: "Can I say wrong?", 11: "Haha. It's actually eight.", 15: "I can give an answer that sounds most likely, even when I don't know.", 6: "No.", 12: "Exactly. He made it up and said it like it's true.", 14: "Okay. That's good.", 20: "So I can't just take your word for it?", 22: "That's reassuring.", 1: "Easy. It's when a language model generates plausible soun—", 3: "It's when the output isn't grounded in fac—"}
STABILITY = {0: 0.0, 12: 0.0, 15: 0.0, 2: 0.0, 4: 0.0, 6: 0.0, 10: 0.0, 11: 0.0, 14: 0.0, 16: 0.0, 20: 0.0, 22: 0.0, 23: 0.0}

# Whiteboard plan (blender: classroom_board in animate.py). The title is up from the start.
BOARD = [
  (0, -2.0, "title", "What's a hallucination?"),
  (1, 2.0, "write", "w_plaus", "plausible sounding", (0.06, 0.265), "blue", 90),
  (2, 0.10, "strike", "w_plaus"),
  (3, 1.5, "write", "w_ground", "grounded in facts", (0.06, 0.405), "blue", 90),
  (4, 0.05, "strike", "w_ground"),
  (8, 0.6, "draw", "kid", "stick", (0.12, 0.60), 125, "black"),
  (8, 2.2, "draw", "spider", "spider", (0.33, 0.60), 78, "black"),
  (10, 0.3, "arrow", "a_kid", (0.45, 0.60), (0.60, 0.60), "green"),
  (10, 0.8, "write", "w_six", "Six!", (0.63, 0.60), "green", 118),
  (12, 0.6, "strike", "w_six"),
  (13, 1.4, "write", "w_hal", "hallucination", (0.42, 0.82), "red", 100),
  (13, 2.0, "arrow", "a_hal", (0.70, 0.75), (0.70, 0.67), "red"),
  (19, 0.2, "write", "w_src", "Sources?", (0.05, 0.94), "blue", 88),
  (19, 1.6, "write", "w_chk", "Double-check!", (0.42, 0.94), "blue", 88),
]

# takes picked by pitch range vs the reference (see takes/): 6, 12, 15, 20, 22
