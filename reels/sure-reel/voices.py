"""Voice the "Are you sure?" reel (ElevenLabs v3 via the proxy; key injected).
Each line is generated ONCE and cached in vo/ (re-runs never spend credits again) and checked with speech-to-text.
Writes dialogue.wav and lines.json (t, d, 24 fps mouth envelope); captions are the user's script (CAPTIONS)."""
import json, os, re, subprocess, urllib.request, uuid
import numpy as np

VOICES = {'M': 'dzZghL9aPTcCifX82myZ', 'C': 'K6tqiJ0lVwyTVpsyAgQq'}   # Maya, Claude (same voices as every reel)
SR, FPS = 44100, 24
from script import SCRIPT, CAPTIONS
SAY = {i: t for i, (w, t, sh, ac, _) in enumerate(SCRIPT)}
START, PAUSE, TAIL, MIN_SHOT = 0.48, 0.55, 1.8, 1.10
PAUSE_BEFORE = {1: 0.46, 2: 0.61, 3: 0.52, 4: 0.56, 5: 0.63, 6: 0.44, 7: 0.93, 8: 0.42, 9: 0.37, 10: 0.51, 11: 1.17, 12: 0.44, 13: 0.54, 14: 1.93, 15: 0.58, 16: 0.52, 17: 0.33, 18: 0.61, 19: 0.56, 20: 1.11, 21: 0.56, 22: 1.17}   # the reference's beats: its long comic pauses in full, the quick back-and-forth a touch tighter (our lines run longer)
TEMPO = {1: 1.15, 2: 1.15, 3: 1.15, 9: 1.15, 10: 1.15, 11: 1.2, 12: 1.2, 14: 1.15, 17: 1.1, 18: 1.2, 21: 1.15}   # brisker, like the reference (pitch unchanged, max 1.2)
MAXGAP = {12: 0.45, 22: 0.40, 18: 0.08}
BEATS = {0: {1: 0.62}, 12: {0: 0.62, 3: 0.66}}   # REF pauses inside lines: 'Claude, ... are you sure?'  'Okay. ... Don't change your answer. ... Is it'
os.makedirs('vo', exist_ok=True)
L = [dict(who=w, text=CAPTIONS[i], shot=sh, act=ac) for i, (w, t, sh, ac, _) in enumerate(SCRIPT)]
E = {'fps': FPS, 'lines': L}


def post(url, body, ctype):
    r = urllib.request.Request(url, data=body, headers={'xi-api-key': 'proxy-injected', 'Content-Type': ctype})
    return urllib.request.urlopen(r).read()


def tts(i, who, text):
    import hashlib
    import glob
    key = f'{who}|{VOICES[who]}|{text}'
    h = hashlib.sha1(key.encode()).hexdigest()[:10]
    old = glob.glob(f"vo/*_{who}_{h}.mp3")            # same words + voice already generated: reuse it (no credits)
    path = old[0] if old else f"vo/{i:02d}_{who}_{h}.mp3"
    if not os.path.exists(path):
        body = json.dumps({'text': text, 'model_id': 'eleven_v3', 'voice_settings': {'stability': 0.5}}).encode()
        open(path, 'wb').write(post(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICES[who]}?output_format=mp3_44100_128',
                                    body, 'application/json'))
        print('  generated', path)
    return path


def stt(path):
    cache = path + '.txt'
    if not os.path.exists(cache):
        bnd = uuid.uuid4().hex
        body = (f'--{bnd}\r\nContent-Disposition: form-data; name="model_id"\r\n\r\nscribe_v1\r\n--{bnd}\r\n'
                f'Content-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n').encode() \
            + open(path, 'rb').read() + f'\r\n--{bnd}--\r\n'.encode()
        open(cache, 'w').write(json.loads(post('https://api.elevenlabs.io/v1/speech-to-text', body,
                                               f'multipart/form-data; boundary={bnd}'))['text'])
    return open(cache).read()


DIG = {'0': 'zero', '1': 'one', '2': 'two', '3': 'three', '4': 'four', '5': 'five', '6': 'six', '7': 'seven', '8': 'eight', '9': 'nine'}
def words(t):
    t = re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', t.lower())
    t = re.sub(r'(\d)\.(\d)\s*%', lambda m: f' {DIG[m.group(1)]} point {DIG[m.group(2)]} percent ', t)
    t = re.sub(r'(\d)\.(\d)', lambda m: f' {DIG[m.group(1)]} point {DIG[m.group(2)]} ', t)
    t = t.replace('%', ' percent ').replace('c.t.r', 'ctr').replace('c t r', 'ctr')
    return re.sub(r"[^a-z' ]", ' ', t).split()


def squeeze(a, maxgap=0.30):
    """shorten silent pauses inside a line to maxgap seconds (the voice itself is untouched)"""
    hop = 441; e = np.array([np.sqrt(np.mean(a[k:k + hop] ** 2)) for k in range(0, len(a), hop)])
    quiet = e < 0.05 * e.max(); out = []; k = 0; n = len(e)
    while k < n:
        j = k
        while j < n and quiet[j] == quiet[k]: j += 1
        seg = a[k * hop:j * hop]
        if quiet[k] and (j - k) * hop / SR > maxgap and 0 < k and j < n:
            h = int(maxgap * SR) // 2; seg = np.concatenate([seg[:h], seg[-h:]])
        out.append(seg); k = j
    return np.concatenate(out)


def runs(a, thr=0.05):
    """internal quiet runs (start, end) in samples"""
    hop = 441; e = np.array([np.sqrt(np.mean(a[k:k + hop] ** 2)) for k in range(0, len(a), hop)])
    q = e < thr * e.max(); out = []; k = 0; n = len(e)
    while k < n:
        j = k
        while j < n and q[j] == q[k]: j += 1
        if q[k] and 0 < k and j < n and (j - k) * hop / SR >= 0.06: out.append((k * hop, j * hop))
        k = j
    return out


def widen(a, want):
    """lengthen the n-th pause inside a line to the reference's beat: want = {n: seconds} (voice untouched)"""
    rs = runs(a)
    for n in sorted(want, reverse=True):
        if n >= len(rs): continue
        s0, s1 = rs[n]; add = int(want[n] * SR) - (s1 - s0)
        if add > 0:
            m = (s0 + s1) // 2
            a = np.concatenate([a[:m], np.zeros(add, np.float32), a[m:]])
    return a


def load(path, tempo=1.0, phone=False, maxgap=0.30):
    af = [f'atempo={tempo:.4f}'] if tempo != 1.0 else []
    if phone: af += ['highpass=f=200', 'lowpass=f=6000', 'equalizer=f=2500:t=q:w=1.0:g=2']   # v36: lighter phone line, clearer agent voice
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, *(['-af', ','.join(af)] if af else []),
                          '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).copy()
    nz = np.where(np.abs(a) > 0.012)[0]
    a = a[max(0, nz[0] - 500): nz[-1] + 2500].copy()
    a = squeeze(a, maxgap)
    a[:200] *= np.linspace(0, 1, 200); a[-1200:] *= np.linspace(1, 0, 1200)
    return a


takes, report = [], []
for i, l in enumerate(L):
    p = tts(i, l['who'], SAY[i])
    heard = stt(p)
    ok = words(heard) == words(SAY[i])
    a = load(p, tempo=TEMPO.get(i, 1.0), maxgap=MAXGAP.get(i, 0.30))
    if i in BEATS: a = widen(a, BEATS[i])
    if os.environ.get('SHOW_RUNS'): print(i, [(round(x / SR, 2), round(y / SR, 2)) for x, y in runs(a)], round(len(a) / SR, 2))
    a = a / (np.sqrt(np.mean(a[np.abs(a) > 0.01] ** 2)) + 1e-9) * 0.10     # level every line the same
    takes.append(a)
    report.append((i, heard, ok))
t = START
for i, l in enumerate(L):
    if i:
        prev = L[i - 1]
        t = max(prev['t'] + len(takes[i - 1]) / SR + PAUSE_BEFORE.get(i, PAUSE), prev['t'] + MIN_SHOT)
    l['t'] = round(t, 3)
TOTAL = round(L[-1]['t'] + len(takes[-1]) / SR + TAIL, 2)
E['duration'] = TOTAL
mix = np.zeros(int(TOTAL * SR), np.float32)
out = []
for i, l in enumerate(L):
    a = takes[i]; s0 = int(l['t'] * SR); n = len(a)
    mix[s0:s0 + n] += a
    hop = SR // FPS
    env = [float(np.sqrt(np.mean(a[k:k + hop] ** 2))) for k in range(0, n, hop)]
    mx = max(env) or 1.0
    l['d'] = round(n / SR, 3); l['env'] = [round(min(1.0, e / mx * 1.25), 3) for e in env]
    nxt = L[i + 1]['t'] if i + 1 < len(L) else TOTAL
    out.append(f"{i:2d} {l['who']} t={l['t']:6.2f} d={l['d']:5.2f} gap={nxt - l['t'] - l['d']:5.2f} {'OK ' if report[i][2] else 'STT?'} heard: {report[i][1]}")
mix = np.clip(mix, -1, 1)
pcm = (mix * 32767).astype(np.int16).tobytes()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', 'dialogue.wav'], input=pcm)
json.dump(E, open('lines.json', 'w'))
print('\n'.join(out)); print('TOTAL', TOTAL)
