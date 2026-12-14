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
    # front-on, a little above the table (reference wide): her on the pillow, both mascots facing us, lamp + end table left
    "wide":   ("Cam_MorningWide", (-0.34, -1.72, 0.90), (-0.38, 0.30, 0.72), 30, 4.0, (-0.10, -0.20, 0.60)),
    # closer wide (her + both mascots), for Codex's punchline
    "wide2":  ("Cam_MorningWide2", (-0.33, -1.30, 0.80), (-0.37, 0.25, 0.71), 25, 3.2, (-0.05, -0.40, 0.58)),
    # Claude close-up at table height, her face soft behind him
    "claude": ("Cam_ClaudeCU", (-0.49, -1.12, 0.58), (-0.61, 0.0, 0.71), 46, 1.8, "Mascot_FocusTarget"),
    # Codex close-up at table height, the lavender throw soft behind
    "codex":  ("Cam_CodexCU", (-0.08, -1.12, 0.58), (-0.19, 0.0, 0.69), 46, 1.8, "Codex_FocusTarget"),
    # her close-up from the table side, face filling the frame
    "maya":   ("Cam_MayaCU", (-0.08, -0.66, 0.90), (-0.62, 0.58, 0.84), 36, 2.0, "Human_FocusTarget"),
    # tighter close-up
    "maya2":  ("Cam_MayaCU2", (-0.24, -0.36, 0.89), (-0.62, 0.58, 0.84), 42, 2.0, "Human_FocusTarget"),
}
EXPOSURE = -0.9
