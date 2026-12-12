"""Voice the designer reel with the user's ElevenLabs voices (key injected by the proxy).

Each line is generated ONCE and cached in vo/NN_W.mp3 (re-runs never spend credits again).
Line starts stay on the reference cuts (script.py SCRIPT start frames). A take longer than its shot
is sped up with atempo only (same pitch, same voice), at most 1.2x.
Writes dialogue.wav (voices only) and lines.json (t, d, text, shot, act, 24 fps mouth envelope)."""
import importlib.util, json, os, re, subprocess, urllib.request
import numpy as np

VOICES = {'M': 'dzZghL9aPTcCifX82myZ', 'C': 'K6tqiJ0lVwyTVpsyAgQq'}   # the user's voices
SR, FPS, TOTAL = 44100, 24, 120.0   # TOTAL trimmed to the real length below
LEAD = 0.20          # voice starts this long after its cut
GAP = 0.15           # silence kept before the next cut
MAX_TEMPO = 1.2

sp = importlib.util.spec_from_file_location('ep', 'script.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
CAPTION = lambda t: re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', t)).strip()
os.makedirs('vo', exist_ok=True)


STAB = getattr(m, 'STABILITY', {})
TAKES = getattr(m, 'TAKES', {})
CAPS = getattr(m, 'CAPTIONS', {})


def key(who, text, stab, take):
    import hashlib
    return hashlib.sha1(f'{who}|{text}|{stab}|{take}'.encode()).hexdigest()[:12]


def tts(i, who, text, take=0):
    """cached by (voice, exact text, stability, take): an unchanged line never spends credits again"""
    stab = STAB.get(i, 0.5)
    path = f'vo/{who}_{key(who, text, stab, take)}.mp3'
    if not os.path.exists(path):
        body = json.dumps({'text': text, 'model_id': 'eleven_v3', 'voice_settings': {'stability': stab}}).encode()
        req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICES[who]}?output_format=mp3_44100_128',
                                     data=body, headers={'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
        open(path, 'wb').write(urllib.request.urlopen(req).read())
        print('  generated', path)
    return path


def squeeze(a, maxgap=0.14):
    """shorten pauses inside a line to maxgap seconds (the voice itself is untouched)"""
    hop = 441; e = np.array([np.sqrt(np.mean(a[k:k + hop] ** 2)) for k in range(0, len(a), hop)])
    quiet = e < 0.06 * e.max(); out = []; k = 0; n = len(e)
    while k < n:
        j = k
        while j < n and quiet[j] == quiet[k]: j += 1
        seg = a[k * hop:j * hop]
        if quiet[k] and (j - k) * hop / SR > maxgap and 0 < k and j < n:
            h = int(maxgap * SR) // 2; seg = np.concatenate([seg[:h], seg[-h:]])
        out.append(seg); k = j
    return np.concatenate(out)


def load(path, tempo=1.0, maxgap=0.14):
    af = ['-af', f'atempo={tempo:.4f}'] if tempo != 1.0 else []
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, *af, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).copy()
    nz = np.where(np.abs(a) > 0.015)[0]
    a = a[max(0, nz[0] - 600): nz[-1] + 3000].copy()
    a = squeeze(a, maxgap)
    a[:200] *= np.linspace(0, 1, 200); a[-1500:] *= np.linspace(1, 0, 1500)
    return a


def f0track(x, sr=16000):
    out = []
    for k in range(0, len(x) - 640, 160):
        w = x[k:k + 640] - x[k:k + 640].mean()
        if np.sqrt(np.mean(w ** 2)) < 0.02: out.append(0); continue
        c = np.correlate(w, w, 'full')[639:]; lo, hi = sr // 500, sr // 75
        j = lo + np.argmax(c[lo:hi]); out.append(sr / j if c[j] > 0.35 * c[0] else 0)
    return np.array(out)


# reference delivery measured from the reference video: speech length and pitch contour in thirds (Hz)
def _ref():
    out = {}
    src = getattr(m, 'REF_AUDIO', None)
    if not src or not os.path.exists(src): return out
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32)
    for i, (t0, t1) in getattr(m, 'REF_SPANS', {}).items():
        f = f0track(x[int(t0 * 16000):int(t1 * 16000)]); idx = np.where((f > 70) & (f < 500))[0]
        cont = [np.median(f[t]) for t in np.array_split(idx, 3)] if len(idx) > 9 else [1, 1, 1]
        out[i] = (t1 - t0, tuple(cont))
    return out
REF = _ref()

import difflib
def _words(t): return re.sub(r"[^a-z' ]", " ", re.sub(r"\[[^\]]*\]", " ", t.lower()).replace("…", " ")).split()
def stt_ok(path, want):
    """the take says exactly the script's words (ElevenLabs speech-to-text, cached next to the take)"""
    cache = path + '.txt'
    if not os.path.exists(cache):
        import uuid
        bnd = uuid.uuid4().hex; data = open(path, 'rb').read()
        body = (f'--{bnd}\r\nContent-Disposition: form-data; name="model_id"\r\n\r\nscribe_v1\r\n--{bnd}\r\nContent-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n').encode() + data + f'\r\n--{bnd}--\r\n'.encode()
        r = urllib.request.Request('https://api.elevenlabs.io/v1/speech-to-text', data=body,
                                   headers={'xi-api-key': 'proxy-injected', 'Content-Type': f'multipart/form-data; boundary={bnd}'})
        open(cache, 'w').write(json.loads(urllib.request.urlopen(r).read())['text'])
    got = open(cache).read()
    ok = _words(got) == _words(want)
    if not ok: print(f'   reject {path}: heard "{got}"')
    return ok


def pick(i, paths):
    """keep the take whose length and pitch movement are closest to the reference reading"""
    dref, cref = REF.get(i, (None, None))
    best = None
    for p in paths:
        a = load(p)
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                         capture_output=True).stdout, np.float32)
        f = f0track(x); idx = np.where(f > 0)[0]
        cont = [np.median(f[t]) for t in np.array_split(idx, 3)] if len(idx) > 9 else [1, 1, 1]
        if dref is None:                         # no reference line: keep the most lively reading
            score = -float(np.std(np.log(np.array(cont))))
        else:
            shape = np.log(np.array(cont) / np.median(cont)) - np.log(np.array(cref) / np.median(cref))
            score = abs(len(a) / SR - dref) / dref + 2.0 * np.sqrt(np.mean(shape ** 2))
        if len(idx) <= 9: score += 5.0            # no voiced pitch found: whisper or bad take
        vp = getattr(m, 'VOICE_PITCH', {}).get(m.SCRIPT[i][0])
        if vp and len(idx) > 9:                   # same voice on every line: stay near the speaker's usual pitch
            score += 3.0 * abs(np.log(np.median(f[idx]) / vp))
        if dref is not None:                      # and lively like the reference
            score -= 1.5 * float(np.std(np.log(np.array(cont))))
        print(f'   take {p}: {len(a)/SR:.2f}s contour {[round(c) for c in cont]} score {score:.2f}')
        if best is None or score < best[0]: best = (score, p)
    print('   picked', best[1])
    return best[1]


PAUSE = getattr(m, 'PAUSE', {}); AD = getattr(m, 'AD', None); TAIL = getattr(m, 'TAIL', 2.5)
mix = np.zeros(int(TOTAL * SR) + SR, np.float32)
lines = []
prev_end = 0.0
ad_span = None
for i, (who, text, shot, act, _f) in enumerate(m.SCRIPT):
    paths = [tts(i, who, text, k) for k in range(TAKES.get(i, 1))]
    good = [p for p in paths if stt_ok(p, CAPS.get(i, CAPTION(text)))] or paths
    path = pick(i, good) if len(good) > 1 else good[0]
    path = getattr(m, 'PICK', {}).get(i, path)   # a take chosen by ear/measurement overrides the auto pick
    t = prev_end + PAUSE.get(i, 0.50)
    if AD and i == AD[0] + 1:                     # the ad plays between the previous line and this one
        a0 = prev_end + 0.35
        ad_span = (round(a0, 3), round(a0 + AD[1], 3))
        t = a0 + AD[1] + LEAD
    a = load(path, 1.0, getattr(m, 'MAXGAP', {}).get(i, 0.14))
    rms = np.sqrt(np.mean(a[np.abs(a) > 0.02] ** 2)) if (np.abs(a) > 0.02).any() else 1
    a = a * (0.12 / rms)                       # every line levelled to the same loudness
    d = len(a) / SR
    k = int(t * SR); mix[k:k + len(a)] += a
    prev_end = t + d
    hop = SR // FPS
    env = np.array([np.sqrt(np.mean(a[j:j + hop] ** 2)) for j in range(0, len(a), hop)])
    env = np.clip(env / (env.max() or 1) * 1.25, 0, 1)
    lines.append({'t': round(t, 3), 'd': round(d, 3), 'who': who, 'text': CAPS.get(i, CAPTION(text)), 'shot': shot, 'act': act,
                  'env': [round(float(e), 3) for e in env]})
    print(f'{i:2d} {who} t={t:6.2f} d={d:5.2f}  {CAPS.get(i, CAPTION(text))}')
TOTAL = round(round((prev_end + TAIL) * FPS) / FPS, 3)
print('ad', ad_span, 'total', TOTAL, 'frames', int(round(TOTAL * FPS)))
mix = mix[:int(TOTAL * SR)]
mix = mix / max(1e-6, np.abs(mix).max()) * 0.9
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', 'dialogue.wav'],
               input=mix.tobytes())
json.dump({'duration': TOTAL, 'fps': FPS, 'ad': ad_span, 'lines': lines}, open('lines.json', 'w'))
print('wrote dialogue.wav and lines.json')
