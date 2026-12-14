"""Daily life: "Breakfast" (morning sofa set: render with --set sofa_morning).
Cast: Maya (M), Claude (C), Codex (X). Shot pattern, angles and pacing follow the reference reel
(ref.mp4); the set, props and light are our own.
who, text with ElevenLabs v3 tags, shot, acting, pause before (s)."""

SCRIPT = [
  ('M', "[sleepy, thinking] What should I eat for breakfast?", 'wide', 'thinking', 0.2),
  ('C', "[eager, upbeat] Happy to help! Are we looking for something healthy, filling, quick, or—", 'claude', 'excited', 0.35),
  ('X', "Pancakes.", 'codex', 'flat', 0.0),
  ('C', "[slightly offended] I'm not finished asking.", 'claude', 'squint', 0.35),
  ('X', "I am.", 'codex', 'flat', 0.3),
  ('C', "[cheerful] On a scale of one to ten, how do you feel about pancakes?", 'claude', 'tilt', 0.45),
  ('M', "[unsure] Six?", 'maya', 'thinking', 0.4),
  ('C', "[helpful] Would you like your pancake options as a list or a table?", 'claude', 'bounce', 0.4),
  ('M', "[exasperated] I'd like them on a plate!", 'maya2', 'surprised', 0.35),
  ('X', "She's getting hungrier.", 'codex', 'flat', 0.4),
  ('C', "[defensive] I'm just trying to be helpful.", 'claude', 'look-away', 0.35),
  ('X', "You've asked three questions about one pancake.", 'wide2', 'flat', 0.35),
  ('C', "[curious] Are we optimizing for taste, health, or guilt?", 'claude', 'tilt', 0.45),
  ('M', "[confused] Guilt?", 'maya', 'surprised', 0.35),
  ('C', "[matter-of-fact] It's a common breakfast outcome.", 'claude', 'tilt', 0.35),
  ('M', "[frustrated] Enough! I make decisions for everyone all day. I can't decide this.", 'maya2', 'worried', 0.45),
  ('X', "Then don't. Heat the pan, mix, pour, and flip. Done.", 'codex', 'flat', 0.4),
  ('M', "[relieved] Fine. Pancakes, it is.", 'maya2', 'flat', 0.45),
  ('C', "[disappointed] But I had a list ready.", 'claude', 'look-away', 0.4),
  ('M', "[flatly] Email it to me.", 'maya2', 'flat', 0.35),
  ('C', "[excited] Really? You want to see it?", 'claude', 'excited', 0.35),
  ('M', "[deadpan] No.", 'maya2', 'flat', 0.45),
  ('X', "See? I told you four questions ago.", 'wide', 'flat', 0.5),
]
# Codex takes chosen earlier (voice_design/CHOSEN.md), by line index
CODEX_TAKES = {2: "vo/X_46dd77e35fdd.mp3", 4: "vo/X_sts_d2b100d9cbe2.mp3", 9: "vo/X_sts_b2c5906130eb.mp3",
               11: "vo/X_splice_onepancake.wav", 16: ["vo/X_sts_f77a9961aea4.mp3", "vo/X_c3f257eebbee.mp3"],
               22: "vo/X_sts_4469003f376c.mp3"}

# Cameras: {shot: (camera, location, target, lens, f-stop, focus object or point)}
CAMS = {
    # reference wide: front-on, a little above the table, looking slightly down - whole table with its legs,
    # her lying on the pillow behind, Claude and Codex standing on the table facing her side, lamp at the left
    "wide":   ("Cam_MorningWide", (-0.58, -2.20, 0.86), (-0.58, 0.40, 0.74), 36, 5.6, (-0.62, -0.10, 0.65)),
    # closer wide (her + both mascots), for Codex's punchline
    "wide2":  ("Cam_MorningWide2", (-0.60, -1.75, 0.84), (-0.60, 0.40, 0.76), 38, 4.0, (-0.62, -0.05, 0.65)),
    # Claude close-up at table height, her face big and soft behind him (reference)
    "claude": ("Cam_ClaudeCU", (-0.98, -1.20, 0.635), (-0.78, 0.30, 0.86), 52, 1.8, "Mascot_FocusTarget"),
    # Codex close-up at table height, her blanket soft behind (reference)
    "codex":  ("Cam_CodexCU", (-0.46, -1.20, 0.635), (-0.32, 0.30, 0.86), 52, 1.8, "Codex_FocusTarget"),
    # her close-up from the table: face on the pillow filling the frame
    "maya":   ("Cam_MayaCU", (-0.45, -0.42, 0.84), (-0.70, 0.60, 0.88), 40, 2.0, "Human_FocusTarget"),
    # tighter close-up
    "maya2":  ("Cam_MayaCU2", (-0.54, -0.18, 0.86), (-0.70, 0.60, 0.89), 42, 2.0, "Human_FocusTarget"),
}
EXPOSURE = -0.9
