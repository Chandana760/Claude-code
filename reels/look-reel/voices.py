"""Voice the Retell reel (ElevenLabs v3 via the proxy; key injected).

Each line is generated ONCE and cached in vo/ (re-runs never spend credits again) and checked with speech-to-text.
The timeline follows the takes at their natural speed (no atempo): each line starts a short pause after the one
before. The agent is heard through a light phone-line EQ. Writes dialogue.wav and lines.json (t, d, 24 fps mouth envelope)."""
import json, os, re, subprocess, urllib.request, uuid
import numpy as np

VOICES = {'M': 'dzZghL9aPTcCifX82myZ', 'C': 'K6tqiJ0lVwyTVpsyAgQq', 'X': 'r7RYga8dg1UIIL7P5C7G'}   # Maya, Claude, Codex (standing cast)
SR, FPS = 44100, 24
from script import SCRIPT
from dlg import take as dlg_take
from v7takes import take as v7_take
from v9takes import take as v9_take
from sts import take as sts_take
V12 = {int(k): p for k, p in json.load(open('vo/v12/pick.json')).items()}   # v12maya.py: Maya lines 10-21 + Claude line 13
SAY = {   # what each voice is asked to say (v3 delivery tags are not spoken)
    0: "[curious] Claude, how many leads came in yesterday?",
    1: "[cheerfully] You had forty-two—",
    2: "[brisk] How much did we spend on ads?",
    3: "[quickly] Eight thousand five hund—",
    4: "[quickly] How many converted?",
    5: "[cheerfully] Sev—",
    6: "[brisk] When's my next call?",
    7: "[dryly] You ask me the same four things every morning.",
    8: "[sheepishly] And every morning I forget to open you.",
    9: "[matter-of-fact] I noticed. Fine, I'll go where you actually look.",
    10: "[curious] Where's that?",
    11: "[teasing] You're on my home screen.",
    12: "[proudly] I made a widget.",
    13: "[cheerfully] It's connected to your lead tracker.",
    14: "[surprised] Wait... now it's a chart.",
    15: "[matter-of-fact] You got numbers. Numbers get a chart.",
    16: "[curious] What did you even use?",
    17: "[simply] Glance.",
    18: "[delighted] Oh, I love this already!",
    19: "[deadpan] Can I have that widget?",
    20: "[quickly, upbeat] Shared it. Subscribe.",
    21: "[playfully] So now I'll look at you more than Instagram.",
    22: "[casually] That was the plan.",
}
# brisk morning back-and-forth: her next question cuts in right after each cut-off answer (reference)
START, PAUSE, TAIL, MIN_SHOT = 0.44, 0.58, 1.8, 0.45
SKIP = {11: 0.17, 16: 0.28}   # a breath before "Glance." left out
# reference timing (its own audio, transcribed): cut-off answers are clipped short and her next question comes right in;
# a 2.6 s silent beat on the phone while the widget pops in before "You're on my home screen"; "I made a widget" runs
# straight on into "It's connected..."; a beat while it turns into a chart; a beat on the phone after "Glance."
PAUSE_BEFORE = {1: 0.76, 2: 0.12, 4: 0.12, 6: 0.12, 7: 1.0, 8: 0.66, 9: 1.0, 10: 0.62, 11: 2.6, 12: 0.62, 13: 0.3, 14: 1.4, 15: 0.58, 16: 0.95, 17: 0.58, 18: 1.75, 19: 0.98, 20: 0.64, 21: 1.2, 22: 0.6}   # gaps measured from the reference audio
CUT = {1: 1.00, 3: 1.37}   # cut-off answers: seconds kept from the take (clipped right after the cut word, from word timings)
TEMPO = {}
MAXGAP = {7: 0.3, 8: 0.3, 9: 0.6, 14: 0.6, 15: 0.4, 20: 0.35}
os.makedirs('vo', exist_ok=True)
L = [dict(who=w, text=t, shot=sh, act=ac) for w, t, sh, ac, _ in SCRIPT]
E = {'fps': FPS, 'lines': L}


def post(url, body, ctype):
    r = urllib.request.Request(url, data=body, headers={'xi-api-key': 'proxy-injected', 'Content-Type': ctype})
    return urllib.request.urlopen(r).read()


def tts(i, who, text):
    import hashlib
    import glob
    key = f'{who}|{VOICES[who]}|{text}'   # v39: the agent's takes are tied to her voice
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


NUM = {'9': 'nine', '1': 'one', '10': 'ten', '3': 'three', '5': 'five', '100': 'a hundred', "10:00": 'ten'}
def words(t):
    t = re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', t.lower())
    t = re.sub(r'\d+', lambda m: NUM.get(m.group(0), m.group(0)), t)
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
    p = V12.get(i) or sts_take(i) or v9_take(i) or v7_take(i)   # lines 9-22: the reference's reading re-voiced (sts.py);   # v9: Claude lines + 'I love this' scored against the reference (v9takes.py); v7: every line matched to the reference's measured delivery (v7takes.py)
    heard = stt(p)
    ok = words(heard) == words(l['text'])
    a = load(p, tempo=TEMPO.get(i, 1.0), phone=False, maxgap=MAXGAP.get(i, 0.30))
    if i in SKIP:
        a = a[int(SKIP[i] * SR):].copy(); a[:200] *= np.linspace(0, 1, 200)
    if i in CUT:                                   # clipped mid-word: she cuts in (reference)
        n = int(CUT[i] * SR); a = a[:n].copy(); a[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))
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
