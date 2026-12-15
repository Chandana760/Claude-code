"""Voice the script with the user's ElevenLabs voices (API key injected by the network proxy),
lay the lines out on a timeline, write dialogue.wav + lines.json (timings + 24 fps mouth envelopes)."""
import json, os, re, subprocess, urllib.request
import numpy as np

VOICES = {'M': 'dzZghL9aPTcCifX82myZ', 'C': 'K6tqiJ0lVwyTVpsyAgQq'}
FPS = 24
# who, text, shot, acting, pause-before (s)
SCRIPT = [  # [tags] are ElevenLabs v3 delivery cues; captions show the text without them
  ('M', '[sighs] Claude. Rate my prompt. [pause] Honestly.', 'maya', 'crossed', 0.6),
  ('C', '[cheerful] Ten out of ten!', 'claude', 'bounce', 0.7),
  ('M', "[flatly] I haven't sent it yet.", 'maya', 'crossed', 0.8),
  ('C', '[pause] Based on vibes. [confidently] Ten out of ten.', 'claude', 'look-away', 1.0),
  ('M', '[deadpan] It says... "make it good."', 'wide', 'gesture', 0.8),
  ('C', "[long pause] That's... [carefully] a choice.", 'claude', 'squint', 1.1),
  ('M', '[indignant] You said ten!', 'maya', 'lean', 0.4),
  ('C', '[gently] Make what good? For who? How long?', 'claude', 'bounce', 0.6),
  ('M', '[quietly] A birthday message. For my mum. [pause] Short.', 'maya', 'gesture', 1.0),
  ('C', "[warmly] Now that's a prompt.", 'claude', 'excited', 0.7),
  ('M', '[suspicious] So it was bad.', 'maya', 'crossed', 0.9),
  ('C', '[softly] It was a start. Every good one starts there.', 'claude', 'tilt', 0.7),
  ('M', '[sighs] Okay. Write it.', 'wide', 'crossed', 1.1),
  ('C', "[proudly] Already did. She'll cry.", 'claude', 'bounce', 0.6),
  ('M', '[hopeful] Happy crying?', 'maya', 'lean', 0.7),
  ('C', '[long pause] Mostly.', 'claude', 'look-away', 1.2),
]
if os.path.exists('script.py'):  # an episode folder can bring its own script (run from that folder)
    import importlib.util; _sp = importlib.util.spec_from_file_location('ep_script', 'script.py')
    _m = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_m); SCRIPT = _m.SCRIPT
STABILITY = getattr(_m, 'STABILITY', {}) if '_m' in dir() else {}
CAPTIONS = getattr(_m, 'CAPTIONS', {}) if '_m' in dir() else {}   # per-line caption text when the spoken text differs   # per-line: 0.0 = most expressive (v3 Creative)
MAX_GAP = getattr(_m, 'MAX_GAP', {}) if '_m' in dir() else {}
LEVEL = getattr(_m, 'LEVEL', {}) if '_m' in dir() else {}   # per-line loudness in dB (e.g. measured from a reference reading)
TEMPO = getattr(_m, 'TEMPO', {}) if '_m' in dir() else {}   # line -> atempo (<= 1.2)
TAKES = getattr(_m, 'TAKES', {}) if '_m' in dir() else {}   # line -> existing audio file(s)
VOICES.update(getattr(_m, 'VOICES', {}) if '_m' in dir() else {})
CUT_AFTER = getattr(_m, 'CUT_AFTER', {}) if '_m' in dir() else {}   # line -> word the speaker is cut off after   # per-line cap on pauses inside a take (s); key 'default' for all

CAPTION = lambda t: re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', t)).strip()
SR = 44100
os.makedirs('vo3', exist_ok=True)

def tts(i, who, text):
    if i in TAKES:                            # a take already chosen for this line (e.g. Codex): no new generation
        fs = TAKES[i] if isinstance(TAKES[i], list) else [TAKES[i]]
        parts = []
        for f in fs:
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
            x = np.frombuffer(raw, np.float32); nz = np.where(np.abs(x) > 0.012)[0]
            parts += [x[max(0, nz[0] - int(0.08 * SR)): nz[-1] + int(0.25 * SR)], np.zeros(int(0.3 * SR), np.float32)]   # keep soft onsets and the trailing -s
        return np.concatenate(parts[:-1])
    path = f'vo3/{i:02d}_{who}.mp3'
    if not os.path.exists(path):
        body = json.dumps({'text': text, 'model_id': 'eleven_v3', 'voice_settings': {'stability': STABILITY.get(i, 0.5)}}).encode()
        req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICES[who]}?output_format=mp3_44100_128',
                                     data=body, headers={'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
        open(path, 'wb').write(urllib.request.urlopen(req).read())
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)

t = 0.4; clips = []; lines = []
for i, (who, text, shot, act, pause, *cut) in enumerate(SCRIPT):
    a = tts(i, who, text)
    stt = f'vo3/{i:02d}_{who}.stt.json'
    if i in TAKES:                            # a chosen take is trimmed by ITS OWN word timings (never a stale TTS take's)
        stt = (TAKES[i] + '.stt.json') if (isinstance(TAKES[i], str) and i in MAX_GAP) else ''   # else: level-trimmed whole
    if os.path.exists(stt) and MAX_GAP:       # word timings (ElevenLabs STT): exact trims, tight inner pauses, clean cut-offs
        ws = [w for w in json.load(open(stt))['words'] if w['type'] == 'word']
        cw = CUT_AFTER.get(i)
        if cw:
            k = next(j for j, w in enumerate(ws) if cw in w['text'].lower()); ws = ws[:k + 1]
        cap = MAX_GAP.get(i, MAX_GAP.get('default'))
        segs, s0 = [], max(0.0, ws[0]['start'] - 0.14)   # soft onsets (w-, h-) start before STT's word start
        for w0, w1 in zip(ws, ws[1:]):
            if w1['start'] - w0['end'] > cap:
                segs.append((s0, w0['end'] + cap / 2)); s0 = w1['start'] - cap / 2
        segs.append((s0, ws[-1]['end'] + (0.03 if cw else 0.32)))   # keep the trailing -s / breath
        a = np.concatenate([a[int(x * SR):int(y * SR)] for x, y in segs])
        if cw: f = int(0.012 * SR); a = a.copy(); a[-f:] *= np.linspace(1, 0, f)   # snapped off: she talks over him
        cut = []
    else:
        nz = np.where(np.abs(a) > 0.012)[0]
        a = a[max(0, nz[0] - int(0.08 * SR)): nz[-1] + int(0.25 * SR)]   # keep soft onsets and the trailing -s
    if TEMPO.get(i, 1.0) != 1.0:              # a touch quicker to match the reference pacing (atempo <= 1.2, no pitch change)
        a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                                          '-af', f'atempo={min(1.2, TEMPO[i])}', '-f', 'f32le', '-'],
                                         input=a.astype(np.float32).tobytes(), capture_output=True).stdout, np.float32)
    a = a * (0.11 / max(1e-6, float(np.sqrt(np.mean(a[np.abs(a) > 0.02] ** 2)))))   # every line at the same loudness
    a = a * (10 ** (LEVEL.get(i, 0.0) / 20))                                          # ...then the line's own level (quiet / grim / bright)
    if cut:                                   # interrupted line: cut it off with a 30 ms fade
        n = int(cut[0] * SR); a = a[:n].copy(); f = int(0.03 * SR); a[-f:] *= np.linspace(1, 0, f)
    t += pause; d = len(a) / SR
    hop = SR // FPS
    env = np.array([np.sqrt(np.mean(a[k:k + hop] ** 2)) for k in range(0, len(a), hop)])
    env = np.clip(env / (env.max() or 1) * 1.25, 0, 1)
    lines.append({'t': round(t, 3), 'd': round(d, 3), 'who': who, 'text': CAPTIONS.get(i, CAPTION(text)), 'shot': shot, 'act': act, 'env': [round(float(e), 3) for e in env]})
    clips.append((t, a)); t += d
total = round(t + 0.9, 2)
mix = np.zeros(int(total * SR) + SR, np.float32)
for st, a in clips: k = int(st * SR); mix[k:k + len(a)] += a
mix = np.tanh(mix * 1.6) / 1.6   # soft-clip the odd loud peak instead of turning the whole track down
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', 'dialogue.wav'], input=mix.tobytes())
json.dump({'duration': total, 'fps': FPS, 'lines': lines}, open('lines.json', 'w'))
for l in lines: print(f"{l['t']:6.2f} {l['d']:5.2f} {l['who']} {l['text']}")
print('total', total)
