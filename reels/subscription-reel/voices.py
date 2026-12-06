"""Voice the subscription reel with ElevenLabs v3 (key injected by the proxy): per-voice settings,
3 takes of the last line (keeps the quietest), overlap for the interruption. Writes vo/, lines.json, dialogue.wav."""
import json, os, re, subprocess, urllib.request, importlib.util
import numpy as np
VOICES = {'M': 'dzZghL9aPTcCifX82myZ', 'C': 'K6tqiJ0lVwyTVpsyAgQq', 'N': 'ivIzk1vbfs01q56PzU3F'}   # N: Navi, designed from the reference
# v3 stability takes 0 (creative) / 0.5 (natural) / 1 (robust)
SET = {'M': {'stability': 0.5}, 'C': {'stability': 0.5}, 'N': {'stability': 0.5}}   # natural: keeps each voice itself
SPEED = {}
TAKES = {0: 3, 5: 2, 2: 3, 3: 3, 4: 2, 6: 2, 9: 2, 11: 6, 13: 2, 15: 3}
PITCH = {}   # no pitch shifting: keep the user's voices exactly   # semitones up for the girl: the reference sits ~2-3 st higher (formants kept, same voice)
QUIET = set()
MAXGAP = {3: 0.28, 2: 0.15, 5: 0.3}
CUT = {3: ('manag', 0.55)}   # cut Claude off mid-word: keep this share of the word (the girl cuts in)

def squeeze(a, maxgap):
    """shorten silences inside a line to maxgap seconds (no change to the voice)"""
    hop = 441; e = np.array([np.sqrt(np.mean(a[k:k + hop] ** 2)) for k in range(0, len(a), hop)])
    quiet = e < 0.07 * e.max(); out = []; k = 0; n = len(e)
    while k < n:
        j = k
        while j < n and quiet[j] == quiet[k]: j += 1
        seg = a[k * hop:j * hop]
        if quiet[k] and (j - k) * hop / SR > maxgap and k > 0 and j < n:
            keep = int(maxgap * SR); h = keep // 2; seg = np.concatenate([seg[:h], seg[-h:]])
        out.append(seg); k = j
    return np.concatenate(out)

def cut_word(a, stem, keep):
    """find the word with speech-to-text and stop the audio part-way through it"""
    path = 'vo4/_cut.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', path], input=a.tobytes())
    out = subprocess.run(['curl', '-s', '-X', 'POST', 'https://api.elevenlabs.io/v1/speech-to-text', '-H', 'xi-api-key: x',
                          '-F', 'model_id=scribe_v1', '-F', f'file=@{path}'], capture_output=True, text=True).stdout
    ws = [w for w in json.loads(out)['words'] if w['type'] == 'word' and w['text'].lower().startswith(stem)]
    w = ws[-1]; end = int((w['start'] + keep * (w['end'] - w['start'])) * SR)
    b = a[:end].copy(); b[-220:] *= np.linspace(1, 0, 220)
    print('  cut at', w['text'], round(end / SR, 2))
    return b

CHOSEN = {0: 'picks/line01_maya_2.mp3', 11: 'picks/line12_maya_1.mp3', 15: 'picks/line16_claude_1.mp3'}   # the user's picks
PICK = {}   # lowest, most deflated 'I was close' (reference ~100-160 Hz)
BRIGHT = {11: 2.5}
SKIP_GASP = set()   # drop the gasp before the first word
def from_first_word(a):
    path = 'vo4/_head.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', path], input=a.tobytes())
    out = subprocess.run(['curl', '-s', '-X', 'POST', 'https://api.elevenlabs.io/v1/speech-to-text', '-H', 'xi-api-key: x',
                          '-F', 'model_id=scribe_v1', '-F', f'file=@{path}'], capture_output=True, text=True).stdout
    w = next(w for w in json.loads(out)['words'] if w['type'] == 'word')
    st = max(0, int((w['start'] - 0.04) * SR)); b = a[st:].copy(); b[:220] *= np.linspace(0, 1, 220)
    print('  starts at', w['text'], round(st / SR, 2))
    return b

TARGET_D = {15: 1.0, 3: 4.2, 2: 1.5, 0: 3.5}   # reference line lengths (s)
TEMPO = {3: 1.18, 2: 1.15}   # reference pace for these two lines (speed only, same pitch and voice)   # reference pace (pitch kept)
FPS, SR = 24, 44100
sp = importlib.util.spec_from_file_location('s', 'script.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
CAPTION = lambda t: re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', t)).strip().lstrip('.').strip()
os.makedirs('vo4', exist_ok=True)
TTS = getattr(m, 'TTS_TEXT', {})

def f0med(x, sr=SR):
    x = x[::2]; sr //= 2; out = []
    for k in range(0, len(x) - 900, 450):
        w = x[k:k + 900] - x[k:k + 900].mean()
        if np.sqrt(np.mean(w ** 2)) < 0.03: continue
        c = np.correlate(w, w, 'full')[len(w) - 1:]; lo, hi = sr // 600, sr // 80
        j = lo + np.argmax(c[lo:hi])
        if c[j] > 0.3 * c[0]: out.append(sr / j)
    return np.median(out) if out else 0

def get(path, who, text, i):
    if not os.path.exists(path):
        vs = dict(SET[who])
        body = json.dumps({'text': text, 'model_id': 'eleven_v3', 'voice_settings': vs}).encode()
        req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICES[who]}?output_format=mp3_44100_128',
                                     data=body, headers={'xi-api-key': 'proxy', 'Content-Type': 'application/json'})
        for attempt in range(3):                         # re-take a line whose audio stops mid-word
            data = urllib.request.urlopen(req).read(); open(path, 'wb').write(data)
            x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32)
            if np.sqrt(np.mean(x[-2205:] ** 2)) < 0.15 * np.sqrt(np.mean(x ** 2)): break
            print('  cut-off ending, re-taking', path)
    tempo = TEMPO.get(i, TEMPO.get(who, 1.0)); st = PITCH.get(i, PITCH.get(who, 0.0))
    af = f'atempo={tempo}' + (f',rubberband=pitch={2 ** (st / 12):.5f}:formant=preserved' if st else '')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-af', af, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    nz = np.where(np.abs(a) > 0.012)[0]
    a = a[max(0, nz[0] - 800): nz[-1] + 4000].copy()
    a = squeeze(a, MAXGAP.get(i, 0.35))
    a[-1500:] *= np.linspace(1, 0, 1500)
    return a

t = 0.4; clips = []; lines = []
for i, (who, text, shot, act, pause) in enumerate(m.SCRIPT):
    takes = [get(CHOSEN[i], who, text, i)] if i in CHOSEN else [get(f'vo4/{i:02d}_{who}_{k}.mp3', who, TTS.get(i, text), i) for k in range(TAKES.get(i, 1))]
    if i in PICK:
        a = takes[PICK[i]]
    elif i in BRIGHT:                                    # quick, high and loud (reference)
        ok = [x for x in takes if len(x) / SR < BRIGHT[i]] or takes
        a = max(ok, key=lambda x: f0med(x) * np.sqrt(np.mean(x ** 2)))
    elif i in TARGET_D:
        a = min(takes, key=lambda x: abs(len(x) / SR - TARGET_D[i]))
    elif i in QUIET:
        a = min(takes, key=lambda x: np.sqrt(np.mean(x ** 2)) * len(x) ** 0.25)   # quietest, flattest take
    else:
        a = max(takes, key=lambda x: f0med(x) / (len(x) / SR) ** 0.3)            # most energetic: highest pitch, quickest
    print(i, who, [f'{f0med(x):.0f}Hz/{len(x)/SR:.2f}s' for x in takes])
    if i in SKIP_GASP:
        a = from_first_word(a)
    if i in CUT:
        a = cut_word(a, *CUT[i])
    t = max(0.4, t + pause); d = len(a) / SR
    hop = SR // FPS
    env = np.array([np.sqrt(np.mean(a[k:k + hop] ** 2)) for k in range(0, len(a), hop)])
    env = np.clip(env / (env.max() or 1) * 1.25, 0, 1)
    lines.append({'t': round(t, 3), 'd': round(d, 3), 'who': who, 'text': CAPTION(text), 'shot': shot, 'act': act, 'env': [round(float(e), 3) for e in env]})
    clips.append((t, a, who)); t += d
total = round(t + 1.6, 2)
mix = np.zeros(int(total * SR) + SR, np.float32)
GAIN = {'M': 1.0, 'C': 1.0, 'N': 1.0}
for st, a, w in clips: k = int(st * SR); mix[k:k + len(a)] += a * GAIN[w]
mix = mix / max(1e-6, np.abs(mix).max()) * 0.9
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', 'dialogue.wav'], input=mix.tobytes())
json.dump({'duration': total, 'fps': FPS, 'lines': lines}, open('lines.json', 'w'))
for l in lines: print(f"{l['t']:6.2f} {l['d']:5.2f} {l['who']} {l['text']}")
print('total', total)
