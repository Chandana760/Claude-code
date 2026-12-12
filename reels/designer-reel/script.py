"""Daily life: "The designer is on leave" (same desk set, purple night city). Shots follow the reference:
wide   (C: front wide, monitor left, she types)
claude (B: low desk-level close-up, Claude faces camera, her shoulder soft behind)
maya2  (D: front close-up, no phone)
maya   (A: front close-up, phone in her hand)
wide2  (end: wide that slowly pulls back, phone in her hand)
AD     13 s Christmas drinks ad (OpenArt video + text/music/effects) cut in after "Give me a minute." (ad/ folder, composited over the placeholder frames)
Cut times come from the voices: each line starts PAUSE s after the previous voice ends (voices.py writes lines.json)."""
SCRIPT = [   # (who, text with ElevenLabs v3 tags, shot, act, unused) -- lively, quick, no sound-effect tags (reference)
  ('M', "[casually calling him] Claude, [short pause] [hopeful, a little sheepish] can you design an ad?", 'wide', 'flat', 0),   # 0 (reference: falling "Claude," pause, lifted question)
  ('C', "[flat, deadpan, low] That's Alex's job.", 'claude', 'bounce', 0),   # 1 (reference: low flat statement)
  ('M', "[slightly stressed, talking quickly] Alex is on leave until Monday. The campaign launches tomorrow!", 'maya2', 'flat', 0),   # 2
  ('C', "[calm, matter-of-fact] Give me a minute.", 'claude', 'bounce', 0),   # 3
  ('M', "[impressed, surprised] Wait, you made this?", 'maya2', 'flat', 0),   # 4  (after the ad)
  ('C', "[casual, quick] With Higgsfield MCP.", 'claude', 'bounce', 0),   # 5
  ('M', "[excited, quick] I'm sending it to Alex!", 'wide', 'flat', 0),   # 6
  ('M', "[reading her phone, amused] He replied. He's asking who made this.", 'maya', 'flat', 0),   # 7
  ('C', "[modest, warm] Tell him it was a team effort.", 'claude', 'bounce', 0),   # 8  extra line: Claude close-up
  ('M', "[reading aloud, mimicking a picky boss] He says, move the logo three pixels to the left.", 'maya', 'flat', 0),   # 9
  ('C', "[short pause, honest] He's right.", 'claude', 'bounce', 0),   # 10
  ('M', "[resigned, knowing, as if she should have known] Yeah... not surprised.", 'wide2', 'flat', 0),   # 11 extra line: end pull-back, she types
]
# captions show the user's script exactly
CAPTIONS = {0: "Claude, can you design an ad?", 1: "That's Alex's job?", 2: "Alex is on leave until Monday. The campaign launches tomorrow.",
            3: "Give me a minute.", 4: "Wait, you made this?", 5: "With Higgsfield MCP.", 6: "I'm sending it to Alex.",
            7: "He replied. He's asking who made this.", 8: "Tell him it was a team effort.",
            9: "He says move the logo three pixels to the left.", 10: "He's right.", 11: "Yeah…! Not surprised."}
TAKES = {i: 3 for i in range(12)}              # 3 expressive takes per line; voices.py keeps the closest to the reference
TAKES[5] = 6; TAKES[0] = TAKES[1] = TAKES[11] = 4
MAXGAP = {i: 2.0 for i in range(11)}   # approved takes play exactly as auditioned (their pauses are the reference's)
MAXGAP[11] = 0.30                             # keep her pause after "Claude..." (reference 0.48 s)
#                                  # "With Higgsfield MCP" needs a quicker read (reference 1.5 s)
STABILITY = {i: 0.3 for i in range(12)}        # expressive but the same voice every line
VOICE_PITCH = {'M': 245, 'C': 125}             # median pitch each voice should sit at (reference)
TAKE = {}
PICK = {10: 'vo/C_d53b5fdadb18.mp3', 7: 'vo/sp/07l.mp3', 9: 'vo/sp/09g.mp3', 8: 'vo/aud3/C8a.mp3', 0: 'vo/sp/00n_b.mp3', 1: 'vo/sp/01.mp3', 2: 'vo/sp/02.mp3', 3: 'vo/pt/03.mp3',   # reference delivery, approved
        4: 'vo/aud/04B.mp3', 5: 'vo/aud/05B.mp3', 6: 'vo/M_06a58b82b2fc.mp3',   # approved by the user (audition 5B, 6B, 7C)
        11: 'vo/M_bf25620a55ba.mp3'}  # falls all the way down: resigned, "I should have known"
# reference delivery: (start, end) of the matching line in the reference video (ref.mp3), for take picking
REF_AUDIO = 'ref.mp3'
REF_SPANS = {0: (0.40, 2.02), 1: (2.48, 3.40), 2: (4.24, 7.80), 3: (8.40, 9.10), 4: (22.50, 24.48), 5: (24.84, 26.40),
             6: (26.84, 27.90), 7: (29.24, 31.40), 9: (31.32, 35.36), 10: (35.98, 36.60)}
PAUSE = {0: 0.45, 7: 1.30, 10: 0.70}   # silence before each voice (reference rhythm); default 0.50
AD = (3, 13.0)                         # the ad runs 13 s after line 3 ("Give me a minute.")
TAIL = 2.6                             # end pull-back keeps going after the last line
INSERT_SHOTS = {4: ("wide", 13.0)}     # placeholder frames under the ad

DESK_LAYOUT = {   # solved from the reference wide (shot 9) through Cam_Wide: each prop sits where the video has it
  "Monitor":     ((-0.30, 0.02), 74, (1.05, 1.2, 1.32)),   # reference wide: right beside her, turned to face her, edge at her shoulder, top level with her hair
  "Keyboard":    ((0.31, -0.15), 0, 1.25),   # dark keyboard across her front, behind the mug
  "Mug":         ((0.252, -0.464), 0, (1.69, 1.69, 1.35)),     # white mug front-left of centre, handle to the right
  "StickyNotes": ((0.29, -0.53), 4, (1.85, 1.25, 1.0)),    # white notepad under/in front of the mug, yellow sticky on its right
  "Mascot_Root": ((0.617, -0.446), None, None),   # Claude right of the mug, in front of her left hand
  "City_Near_Buildings":    ((0.0, 2.0), None, None),   # near city block pushed back ~2 m: no rooftop "box" behind her head,
  "City_Near_LightsBlue":   ((0.0, 2.0), None, None),   # it blurs into the night skyline instead (reference)
  "City_Near_LightsYellow": ((0.0, 2.0), None, None),
  }
# Standard set look (purple window, lights, monitor, lamp, plant) is kept as is; only rain is added on the glass
RAIN = False                      # no rain in this one (reference: clear night city)
SCREEN = [(0, 0.0, "dash_ref")]        # dim slate page, soft blue bars top right, pale bars lower left (reference)
SCREEN_GLOW = 1.4                      # dim screen with a soft glow (reference)
MONITOR_LIGHT = (10.0, (0.55, 0.65, 1.0), (0.45, 0.45, 1.20))   # dim blue light from the screen toward her
MUG_HANDLE_FIX = True                  # one-piece handle: no black spots where boxes overlapped
MONITOR_SCREEN_DROP = 0.08             # shorter neck: screen sits low over its base, like the reference
RAIN_STRENGTH = 3.0                # clearly visible white streaks falling past the window (reference)
RAIN_OPACITY = 0.9
RAIN_STREAKS = (85, 90, 200, 3)    # fewer, longer, thicker streaks like the reference
SKY_STOPS = [(0.0, (0.140, 0.050, 0.300)), (1.0, (0.060, 0.022, 0.160))]   # purple night sky through the glass (user's purple)
LIGHT_SET = {"Key_DeskWarm": (120, (1.15, -1.7, 2.2), (0.45, 0.25, 1.25)),   # soft warm-white key from front-right, above the camera
             "Key_MayaWarm": (55, (-0.45, -1.3, 1.75), (0.45, 0.25, 1.25)),  # neutral fill from front-left: no dark side on her face
             "Practical_DeskLamp": (0, None, None),                       # no lamp on this desk, so no orange lamp glow
             "Rim_MascotWarm": (45, None, None),                          # gentle rim on Claude, not an orange flare
             "Rim_WindowPurple": (60, None, None)}                        # dimmer window light: no white glare on the window bars                          # gentle rim on Claude, not an orange flare
LIGHT_COLORS = {"Key_DeskWarm": (1.0, 0.90, 0.80), "Key_MayaWarm": (0.92, 0.94, 1.0)}   # reference: clean neutral light (soft warm-white key, cool-white fill), not orange
LIGHT_SIZE = {"Key_DeskWarm": 2.2, "Key_MayaWarm": 1.6}    # big soft sources: soft natural shadows
MASCOT_ROT_Z = -9                  # Claude faces the wide camera
MASCOT_SHOT_ROT = {"claude": -6}   # close-up: Claude square to the camera (reference)
PROP_COLORS = {"M_Char_Outfit": (0.25, 0.074, 0.30), "M_Char_Tee": (0.040, 0.036, 0.020),   # pink-lilac jacket (image 235) + dark olive top
               "M_NoteOrange": (1.0, 0.80, 0.12), "M_Paper": (0.92, 0.92, 0.90),   # yellow sticky, white notepad
               "M_Keycaps": (0.028, 0.028, 0.045), "M_KeycapsAccent": (0.05, 0.05, 0.08),   # dark navy keyboard (reference)
               "M_WarmWood": (0.16, 0.115, 0.105), "M_WarmWoodDark": (0.075, 0.055, 0.05), "M_DeskFront": (0.045, 0.032, 0.028),   # grey-brown desk like the reference (sampled), not orange wood
               "M_MonitorPlastic": (0.012, 0.012, 0.014)}   # solid dark charcoal monitor casing
DESK_HIDE = ["DeskLamp", "Window_Frame"]   # no lamp; deep box frame replaced by thin glass-wall bars (reference)           # no lamp on the desk (reference)
# Phone in her right hand (screen-left) until the cut to line 14 (reference: she puts it away)
PHONE_TARGET = (-0.16, -0.48, 1.07)     # fist on her chest, just left of and behind the phone
PHONE_REACH = 0.82                      # forearm foreshortened so the hand comes in close to her chest
PHONE_OFFSET = (0.045, 0.03, 0.05)   # phone centred on her chest (x 0.46), top edge just below her chin
PHONE_ROT = (-12, 0, -4)               # 12 deg back, 15 deg turned in toward her face
PHONE_HAND_SCALE = 0.85                 # smaller fist, tucked behind the phone's left side
PHONE_PLAIN = True                   # clean flat back: no camera bump      # phone centred above her fist, hand tucked low behind it (reference)
PHONE_COLOR = (0.0159, 0.0185, 0.0232)   # #22252A dark charcoal
PHONE_SIZE = (0.135, 0.017, 0.235)
HEAD_PHONE_PITCH = 11                  # head tipped toward the phone at her chest as she reads it out (reference)
HEAD_YAW_PHONE = -18                    # face turned a little toward the phone in her right hand (screen left)
HEAD_YAW = 8                           # frames 751+: nets ~6 deg right toward Claude, level
SET_ENV = {"HUMAN_ROT_Z": -2}   # her own look and the original boxy Claude; body square to the camera like the reference
STATIC_RIG = True                      # head locked straight, Claude grounded and still (no hops)
PUPIL_PHONE_DZ = -0.022                # eyes near the middle of the glasses, a touch down (reference)
PUPIL_PHONE_DX = -0.016                # ...and a touch toward the phone (screen left)
PHONE_GLOW = (1.0, 0.72, 0.52, 14.0)   # warm screen glow lighting her face from below (reference)
PHONE_GLOW_LOC = (0.0, 0.14, 0.03)     # above the phone's top edge, clear of her sleeve, facing her face
DESK_EXTEND_LEFT = 0.25            # desk reaches further left (-X) for the monitor
PHONE_FROM = 7                     # she picks up the phone at "He replied."
CUT_EARLY = {7: 0.98}              # cut to her phone a beat early: it buzzes on the cut, then she reads it (fx.py puts the buzz on this cut)
BUZZ = (0.03, 0.78)                # vibration inside the buzz sound (s after it starts), the reference's one long buzz
def POST_BUILD(bpy, lines, fps, cut_lead):
    """the phone vibrates in her hand while it buzzes, and its glow flares up on her face (new message)"""
    import math
    cut = lines[7]['t'] - cut_lead - CUT_EARLY[7]; b0 = cut + 1.0 / fps      # buzz sound starts one frame after the cut
    f0, f1 = int(round((b0 + BUZZ[0]) * fps)) + 1, int(round((b0 + BUZZ[1]) * fps)) + 1
    ph = bpy.data.objects.get('Phone'); gl = bpy.data.objects.get('PhoneGlow')
    if ph is not None:
        for f in range(f0 - 1, f1 + 2):        # a key on every frame: frames land exactly on the shake
            on = f0 <= f <= f1; sgn = 1 if ((f - 1) // 2) % 2 == 0 else -1   # flips on every rendered frame (the reel renders on twos)
            ph.delta_location = (0.0028 * sgn if on else 0.0, 0.0, 0.0012 * -sgn if on else 0.0)
            ph.delta_rotation_euler = (0.0, math.radians(1.4) * sgn if on else 0.0, 0.0)
            ph.keyframe_insert('delta_location', frame=f); ph.keyframe_insert('delta_rotation_euler', frame=f)
    if gl is not None:
        e = gl.data.energy
        for f, k in ((f0 - 1, 1.0), (f0, 2.6), (f0 + 6, 2.0), (f1 + 8, 1.0)):
            gl.data.energy = e * k; gl.data.keyframe_insert('energy', frame=f)
        gl.data.energy = e
    print('POST_BUILD phone buzz frames', f0, f1)
PHONE_UNTIL = 11                   # ...and puts it down to type on the last line ("Yeah... not surprised")
PHONE_HIDE_SHOTS = ["claude"]
TYPING = ((-0.23, -0.77, 0.73), (-0.11, -0.77, 0.73))   # both hands resting on the keyboard (reference)        # Claude close-ups: phone away, her arm resting (reference)
DESK_EXTEND_BACK = 0.06            # desk back edge meets her jacket: she sits right up at the table (image 245)
TORSO_DOWN = 0.44                  # jacket + top continue down to the chair seat behind the desk edge (sitting, not a bust on the desk)
DESK_EXTEND_FRONT = 0.30           # desk front edge ~0.65 m in front of her (reference wide)
DESK_RAISE = -0.02                 # desk top cuts her at the elbows (user line, image 246)
DESK_EXTEND_RIGHT = 0.40           # room right of Claude: no desk end in his low close-up
# Head faces the camera, a touch toward screen-left (her right) like the reference; lower hz = more to screen-left
# Pose B (lines 0-13, phone up): head ~10 deg down to the phone; Pose A (14+): level, eyes slightly down to the desk
HEAD_LINE_ROT = {i: ((0.05 if 7 <= i else 0.0), -0.06, (0.16 if 7 <= i else 0.12)) for i in range(12)}
for i, hz in ((0, 0.12), (6, 0.12), (11, 0.05)):
    HEAD_LINE_ROT[i] = (HEAD_LINE_ROT[i][0], -0.06, hz)
PUPIL_LINE = {i: ((0.0, -0.13) if 7 <= i else (0.06, -0.04)) for i in range(12)}   # on the phone from line 7
DESK_PROPS = {
  "DeskFront": ("panel", (0.075, -0.665, 0.34, 2.35, 0.68), 0),  # closed desk front: no legs or chair under it (reference)
  "BookStack": ("books", (0.98, -0.08, 0.85, [(0.10, 0.09, 0.26), (0.80, 0.13, 0.08)]), -8),   # far right: dark blue-purple book under a coral-red one
  "GlassBars": ("glasswall", (0.0, 1.30, 0.0, (-1.05, -0.20, 0.85, 1.70), (1.95,), (-1.1, 1.1), (0.95, 2.75), 0.95), 0),   # thin black mullions
  "CityBokeh": ("bokeh", (0.0, 2.6, 0.0, 14, (-1.4, 2.0), (0.9, 2.5), [(1.0, 0.42, 0.054), (0.198, 0.138, 0.855)], 2.5), 0),   # #FFAE42 amber + #7B68EE lavender windows
}
SHOT_HIDE = {"Monitor": ["maya", "maya2"], "Mug": ["claude"], "BookStack": ["claude"]}       # clean background in her close-ups (reference)
# Cameras (1080x1920, 24 fps, f/2.2). Pipeline name -> shot name:
#   Cam_Human = Cam_Maya_Phone (REF 1), Cam_Mascot = Cam_Claude (REF 2), Cam_Wide = Cam_Wide (REF 3, 5),
#   Cam_Human2 = Cam_Maya_Close (REF 4), Cam_Wide2 = Cam_End_Pullback (REF 6)
CAMS = {
  "Cam_Wide":   ((0.45, -1.966, 1.58), (0.182, 0.30, 0.953), 30.5, 2.8),   # solved to the reference wide: her glasses at (490, 468)/720x1280, desk edge at 965
  "Cam_Human":  ((0.45, -0.92, 1.38), (0.43, 0.30, 1.37), 44, 2.2),   # solved to REF shot 1: glasses ring 65-495 px, centre (280, 712); phone lower-left
  "Cam_Mascot": ((0.58, -1.30, 0.81), (0.62, -0.40, 0.88), 55, 2.2),   # level with Claude's eyes (his face is not squashed from above); her shoulder soft behind
}
EXTRA_CAMS = {                      # (loc, target, lens, fstop, focus distance)
  "Cam_Human2": ((0.462, -0.87, 1.398), (0.462, 0.30, 1.398), 40, 2.2, 1.12),   # solved to REF shot 15: glasses ring 125-575 px, centre (350, 680)
  "Cam_Wide2":  ((0.45, -1.966, 1.58), (0.182, 0.30, 0.953), 30.5, 2.8, 2.35),   # end: starts on the Cam_Wide framing
}
CAM_PATH = {12: (72, (0.45, -3.29, 2.17), (0.18, 0.30, 0.90), 39.5)}   # whole last shot: pull back and up; mid-shot = REF 23 (glasses (475, 490), Claude 480-620 px)   # key = shot index (the ad placeholder is shot 4)
SMILE_LINES = [11]                  # "More for me." with a smile
BLINK_EVERY = 110                   # quick blinks, not too often
SQUINT_X = 1.2                      # line 7 squint: each eye bar 1.2x wider
SQUINT_Z = 0.45                     # shot 7 squint: eyes scale to 0.45 in Z
CAM_RENAME = {"Cam_Human": "Cam_Maya_Phone", "Cam_Mascot": "Cam_Claude",
              "Cam_Human2": "Cam_Maya_Close", "Cam_Wide2": "Cam_End_Pullback"}   # Cam_Wide keeps its name

EXPOSURE = -0.40                    # one even exposure: her lavender stays the same first shot to last
