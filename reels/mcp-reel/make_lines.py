"""Shot-matching animatic timeline: every line's cut and speech time taken from the reference reel
(Whats_MCP.mp4), so each shot, angle and pose lands exactly where it does there.
(start_of_speech, end_of_speech, cut_time, who, shot, act, text). Placeholder until the user's script."""
import json, wave, numpy as np
L = [
 (0.39, 3.60,  0.00, 'M', 'wide',   'thinking', "Claude. Explain MCP like I'm five."),
 (3.92, 5.50,  3.80, 'C', 'board',  'bounce',   "Easy! It's a protocol tha—"),
 (5.62, 7.00,  5.53, 'M', 'wide',   'flat',     "No. Simpler."),
 (7.93, 10.30, 7.77, 'C', 'board',  'bounce',   "...It lets an AI call tools through a ser—"),
 (10.45, 11.54, 10.33, 'M', 'wide', 'flat',     "I'm five."),
 (12.40, 14.08, 12.30, 'C', 'claude', 'tilt',   "...Can I say \"server\"?"),
 (14.45, 15.05, 14.43, 'M', 'maya',  'flat',    "No."),
 (15.30, 15.31, 15.07, 'C', 'claude', 'look-away', ""),             # silent beat on Claude (reference)
 (16.45, 20.66, 16.37, 'C', 'board', 'tilt',    "Okay. Chargers. Remember when every phone needed its own charger?"),
 (21.19, 22.88, 21.00, 'M', 'wide',  'thinking', "The drawer of cables."),
 (23.38, 30.19, 23.23, 'C', 'board', 'bounce',  "Now one cable fits everything. I'm the phone. Your apps are the plugs. Calendar. Email. Notes."),
 (30.50, 33.95, 30.43, 'C', 'wide',  'bounce',  "Before, every app needed its own special cable to talk to me."),
 (34.37, 38.91, 34.20, 'C', 'board', 'bounce',  "MCP is the one cable. If an app has it, I can plug in and use it."),
 (39.88, 41.54, 39.70, 'M', 'maya',  'thinking', "...That's actually good."),
 (41.95, 45.53, 41.77, 'C', 'wide',  'bounce',  "The app's side is called an MCP server. I'm the client."),
 (46.06, 48.12, 45.90, 'M', 'maya2', 'thinking', "Wait. Isn't that just an API?"),
 (48.64, 56.75, 48.47, 'C', 'board', 'bounce',  "An API is each app's own socket. Every one's a different shape. MCP makes them all the same shape. So I fit all of them."),
 (57.27, 58.92, 57.10, 'M', 'maya2', 'thinking', "So you can read my email now?"),
 (59.42, 60.45, 59.27, 'C', 'claude', 'tilt',   "If you plug me in."),
 (60.88, 63.98, 60.70, 'M', 'maya2', 'surprised', "Can you un-send the one I sent at 2 am?"),
 (65.27, 66.71, 64.00, 'C', 'claude_end', 'look-away', "...No cable fixes that."),
]
FPS = 24
w = wave.open("dialogue.wav"); sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)
lines, early = [], {}
for i, (a, b, cut, who, shot, act, text) in enumerate(L):
    n = max(1, int(round((b - a) * FPS)))
    env = [float(np.sqrt((x[int((a + k / FPS) * sr):int((a + (k + 1) / FPS) * sr)] ** 2).mean() + 1e-9)) for k in range(n)]
    m = max(env) or 1.0
    env = [round(min(1.0, e / (0.6 * m)), 3) if text else 0.0 for e in env]
    lines.append({"t": a, "d": round(b - a, 3), "who": who, "text": text, "shot": shot, "act": act, "env": env})
    if i:
        early[i] = round(a - 0.2 - cut, 3)           # cut exactly where the reference cuts
json.dump({"duration": 68.47, "fps": FPS, "lines": lines}, open("lines.json", "w"))
json.dump(early, open("cut_early.json", "w"))
print(len(lines), early)
