"""Daily life: "Breakfast" (morning sofa set: render with --set sofa_morning).
Cast: Maya (M), Claude (C), Codex (X). Shot pattern, angles and pacing follow the reference reel
(ref.mp4); the set, props and light are our own.
who, text with ElevenLabs v3 tags, shot, acting, pause before (s)."""

SCRIPT = [
  ('M', "What should I eat for breakfast?", 'wide', 'thinking', 0.2),
  ('C', "[politely] Happy to help! Are we looking for something healthy, filling, quick, or—", 'claude', 'excited', 0.35),
  ('X', "Pancakes.", 'codex', 'flat', 0.0),
  ('C', "[irritated, cut off, firmly] I'm not finished asking.", 'claude', 'flat', 0.35),   # eyes stay normal (reference)
  ('X', "[deadpan, unbothered] I am.", 'codex', 'flat', 0.3),
  ('C', "[earnest] On a scale of one to ten, how do you feel about pancakes?", 'claude', 'tilt', 0.45),
  ('M', "[hesitant, sleepy, half asleep] ...Six?", 'maya', 'thinking', 0.4),
  ('C', "[calm, helpful] Would you like your pancake options as a list or a table?", 'claude', 'bounce', 0.4),
  ('M', "[tired, dry] I'd like them on a plate.", 'maya', 'surprised', 0.35),
  ('X', "She's getting hungrier.", 'codex', 'flat', 0.4),
  ('C', "[a little hurt, sincere] I'm just trying to be helpful.", 'claude', 'look-away', 0.35),
  ('X', "You've asked three questions just to choose pancakes?", 'wide', 'flat', 0.35),
  ('C', "[curious] Are we optimizing for taste, health, or guilt?", 'claude', 'tilt', 0.45),
  ('M', "[sleepy, puzzled] ...Guilt?", 'maya', 'surprised', 0.35),
  ('C', "[matter-of-fact] It's a common breakfast outcome.", 'claude', 'tilt', 0.35),
  ('M', "[firm, fed up] Enough! [frustrated] I make decisions for everyone all day. [quietly, defeated] I can't decide this.", 'maya', 'worried', 0.45),
  ('X', "Then don't. Heat the pan, mix, pour, and flip. Done.", 'codex', 'flat', 0.4),
  ('M', "[resigned] Fine. Pancakes, it is.", 'maya', 'flat', 0.45),
  ('C', "[a little disappointed] But I had a list ready.", 'claude', 'squint', 0.4),   # small square eyes (reference)
  ('M', "[flatly] Email it to me.", 'maya', 'flat', 0.35),
  ('C', "[surprised, delighted] Really? [short pause] You want to see it?", 'claude', 'excited', 0.35),
  ('M', "[deadpan] No.", 'maya', 'flat', 0.45),
  ('X', "See? I told you four questions ago.", 'wide', 'flat', 0.5),
]
# Codex takes chosen earlier (voice_design/CHOSEN.md), by line index
CODEX_TAKES = {2: "vo/X_46dd77e35fdd.mp3", 9: "vo/X_sts_b2c5906130eb.mp3",
               11: "vo/X_sts_11u.mp3", 16: ["vo/X_sts_f77a9961aea4.mp3", "vo/X_c3f257_tight.wav"],
               22: "vo/X_sts_4469003f376c.mp3"}

# Cameras: {shot: (camera, location, target, lens, f-stop, focus object or point)}
CAMS = {
    # reference wide: front-on, a little above the table, looking slightly down - whole table with its legs,
    # her lying on the pillow behind, Claude and Codex standing on the table facing her side, lamp at the left
    "wide":   ("Cam_MorningWide", (-0.52, -2.35, 0.96), (-0.52, 0.40, 0.70), 40, 5.6, (-0.62, -0.10, 0.65)),   # tighter, as the reference
    # ending (reference): the wide slowly pulls back; this is where the move ends
    "wide_end": ("Cam_MorningWideEnd", (-0.40, -3.20, 1.03), (-0.46, 0.40, 0.72), 40, 5.6, (-0.62, -0.10, 0.65)),
    # closer wide (her + both mascots), spare
    "wide2":  ("Cam_MorningWide2", (-0.50, -1.75, 0.84), (-0.50, 0.40, 0.76), 38, 4.0, (-0.62, -0.05, 0.65)),
    # Claude close-up at table height, her face big and soft behind him (reference)
    "claude": ("Cam_ClaudeCU", (-0.74, -1.35, 0.53), (-0.72, 0.30, 0.66), 50, 2.8, "Mascot_FocusTarget"),   # further back: Claude smaller, on the table, her face readable behind (reference)
    # Codex close-up at table height, her blanket soft behind (reference)
    "codex":  ("Cam_CodexCU", (-0.28, -1.35, 0.53), (-0.27, 0.30, 0.66), 50, 2.8, "Codex_FocusTarget"),     # further back, as the reference
    # her close-up from the table: face on the pillow filling the frame
    "maya":   ("Cam_MayaCU", (-0.58, -0.42, 1.02), (-0.69, 0.50, 0.99), 40, 2.0, "Human_FocusTarget"),   # whole head with wall above (reference)   # her head now lies lower, on the seat-corner pillow
    # tighter close-up
    "maya2":  ("Cam_MayaCU2", (-0.54, -0.18, 0.76), (-0.68, 0.60, 0.83), 42, 2.0, "Human_FocusTarget"),
}
EXPOSURE = -0.9

# reference line readings re-voiced in Maya's / Claude's voices (speech-to-speech) where the words match the reference
REF_TAKES = {0: "vo/M_sts_00eat.mp3", 3: "vo/C_tts_03d.mp3", 6: "vo/M_tts_06c.mp3", 15: "vo/M_sts_15u.mp3", 14: "vo/C_sts_14.mp3", 19: "vo/M_sts_19.mp3", 21: "vo/M_sts_21.mp3"}
TAKES = {**CODEX_TAKES, **REF_TAKES}
CAPTIONS = {8: "I'd like them on a plate!", 6: "Six?", 13: "Guilt?",
            15: "Enough! I make decisions for everyone all day. I can't decide this."}   # read calm like the reference     # read dry like the reference; caption keeps the script's words
VOICES = {"X": "r7RYga8dg1UIIL7P5C7G"}
# ending (reference): the wide slowly pulls back over the last line, ending on the wide_end framing
CAM_PATH = {22: (130, (-0.40, -3.20, 1.03), (-0.46, 0.40, 0.72), 40)}
# pauses inside a take, capped like the reference timing (s)
MAX_GAP = {"default": 0.6, 20: 0.45}
# a touch quicker on these takes to match the reference pacing (atempo, no pitch change)
TEMPO = {3: 1.1, 11: 1.15, 15: 1.12}
# her close-up is rolled so her face sits near level, as in the reference (degrees)
CAM_ROLL = {"maya": 18}   # eye-level camera rolled so her head sits nearly upright with a gentle tilt (reference)
