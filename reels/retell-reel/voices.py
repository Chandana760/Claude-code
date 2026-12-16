"""Voice the Retell reel (ElevenLabs v3 via the proxy; key injected).

Each line is generated ONCE and cached in vo/ (re-runs never spend credits again) and checked with speech-to-text.
Line start times stay exactly where lines.json has them (the user's cut timeline). A take longer than its window
is sped up with atempo only (same pitch), at most 1.2x. The agent is heard through a phone line (band-pass only).
Writes dialogue.wav (voices only) and lines.json (same t; d + 24 fps mouth envelope)."""
import json, os, re, subprocess, urllib.request, uuid
import numpy as np

VOICES = {'M': 'dzZghL9aPTcCifX82myZ', 'C': 'K6tqiJ0lVwyTVpsyAgQq', 'A': 'hpp4J3VqNfWAUOO0d1Us'}   # Maya, Claude, receptionist
SR, FPS, TOTAL, GAP, MAX_TEMPO = 44100, 24, 47.0, 0.06, 1.2
SAY = {   # what each voice is asked to say (v3 delivery tags are not spoken)
    0: "[tired] Claude, I'm so tired.",
    2: "[frustrated] I've called this voice agent a hundred times. Change the prompt, call it, change it again...",
    3: "[deadpan] And it's still not right.",
    5: "[worried] Five. By Friday.",
    9: "[hesitant] ...Are you open Saturdays?",
    11: "[unsure] ...Sure?",
    13: "[amazed] ...That took three minutes. What is this?",
    14: "Re-tell AI.",                      # spelled so it is said ree-TELL, not "retail"
    16: "[flatly] We don't talk about the first one.",
}
T_FIX = {2: 5.08, 4: 12.32, 14: 41.08, 15: 42.42}                         # "Retell AI." starts a beat sooner in its shot (cut 2 frames earlier)
CAPTION_FIX = {0: "Claude, I am so tired."}  # caption matches what the voice says
os.makedirs('vo', exist_ok=True)
E = json.load(open('lines.json')); L = E['lines']
for _i, _t in T_FIX.items(): L[_i]['t'] = _t
for _i, _c in CAPTION_FIX.items(): L[_i]['text'] = _c


def post(url, body, ctype):
    r = urllib.request.Request(url, data=body, headers={'xi-api-key': 'proxy-injected', 'Content-Type': ctype})
    return urllib.request.urlopen(r).read()


def tts(i, who, text):
    import hashlib
    path = f"vo/{i:02d}_{who}_{hashlib.sha1(f'{who}|{text}'.encode()).hexdigest()[:10]}.mp3"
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


NUM = {'9': 'nine', '1': 'one', '10': 'ten', '3': 'three', '5': 'five', '100': 'a hundred'}
def words(t):
    t = re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', t.lower())
    t = re.sub(r'\d+', lambda m: NUM.get(m.group(0), m.group(0)), t)
    return re.sub(r"[^a-z' ]", ' ', t.replace('retail', 'retell')).split()


def squeeze(a, maxgap=0.16):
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


def load(path, tempo=1.0, phone=False):
    af = [f'atempo={tempo:.4f}'] if tempo != 1.0 else []
    if phone: af += ['highpass=f=320', 'lowpass=f=3400', 'acompressor=threshold=0.1:ratio=3']
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, *(['-af', ','.join(af)] if af else []),
                          '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).copy()
    nz = np.where(np.abs(a) > 0.012)[0]
    a = a[max(0, nz[0] - 500): nz[-1] + 2500].copy()
    a = squeeze(a)
    a[:200] *= np.linspace(0, 1, 200); a[-1200:] *= np.linspace(1, 0, 1200)
    return a


mix = np.zeros(int(TOTAL * SR), np.float32)
report = []
for i, l in enumerate(L):
    text = SAY.get(i, l['text'])
    p = tts(i, l['who'], text)
    heard = stt(p); ok = words(heard) == words(l['text']) or (i == 14 and words(heard) in (['retell','ai'], ['re','tell','ai']))
    end = L[i + 1]['t'] - GAP if i + 1 < len(L) else TOTAL - 0.35
    win = end - l['t']
    a = load(p, phone=l['who'] == 'A')
    tempo = 1.0
    if len(a) / SR > win:
        tempo = min(MAX_TEMPO, (len(a) / SR) / win)
        a = load(p, tempo, phone=l['who'] == 'A')
    a = a / (np.sqrt(np.mean(a[np.abs(a) > 0.01] ** 2)) + 1e-9) * 0.10     # level every line the same
    if l['who'] == 'A': a *= 0.85
    s = int(l['t'] * SR); n = min(len(a), len(mix) - s)
    mix[s:s + n] += a[:n]
    d = n / SR
    hop = SR // FPS
    env = [float(np.sqrt(np.mean(a[k:k + hop] ** 2))) for k in range(0, n, hop)]
    mx = max(env) or 1.0
    l['d'] = round(d, 3); l['env'] = [round(min(1.0, e / mx * 1.25), 3) for e in env]
    report.append(f"{i:2d} {l['who']} {d:5.2f}s / win {win:4.2f}s tempo {tempo:.2f} {'OK ' if ok else 'STT?'} heard: {heard}"
                  + ('  ** OVER WINDOW **' if d > win + 0.02 else ''))
mix = np.clip(mix, -1, 1)
pcm = (mix * 32767).astype(np.int16).tobytes()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', 'dialogue.wav'], input=pcm)
json.dump(E, open('lines.json', 'w'))
print('\n'.join(report))
