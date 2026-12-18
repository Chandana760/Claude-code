"""Voice the Retell reel (ElevenLabs v3 via the proxy; key injected).

Each line is generated ONCE and cached in vo/ (re-runs never spend credits again) and checked with speech-to-text.
The timeline follows the takes at their natural speed (no atempo): each line starts a short pause after the one
before. The agent is heard through a light phone-line EQ. Writes dialogue.wav and lines.json (t, d, 24 fps mouth envelope)."""
import json, os, re, subprocess, urllib.request, uuid
import numpy as np

VOICES = {'M': 'dzZghL9aPTcCifX82myZ', 'C': 'K6tqiJ0lVwyTVpsyAgQq', 'A': 'cuTixVvCOWFxeH3oGE9m'}   # Maya, Claude, receptionist (v39: a warm healthcare front-desk voice)
SR, FPS = 44100, 24
from script import SCRIPT
SAY = {   # what each voice is asked to say (v3 delivery tags are not spoken); unchanged lines reuse their cached take
    0: "[weary, quietly] Claude... I'm so tired.",          # v37
    1: "[gently, concerned] What happened?",                    # v36: caring, not flat (user: "what happened not good")
    2: "[tired, frustrated] I've called this voice agent a hundred times! Change the prompt, make another call, tweak it again,",   # v38
    3: "[sighs] ...and it's still not right.",
    4: "[calm, curious] How many clients need one?",   # v38
    5: "[stressed] Five. By next Friday.",   # v37
    6: "Alright. Send me the dentist's website.",
    7: "[warm, speaking slowly] Done. [short pause] Give it a call.",   # v38: not rushed (user: "give it a call too fast")
    8: "[friendly, natural, smiling] Thanks for calling Bright Smile Dental! How can I help you?",
    9: "[hesitant] Are you open on Saturdays?",
    10: "[friendly, natural] Yes, we're open from nine to one. Would you like me to book you in?",
    11: "[unsure] Sure.",
    12: "[friendly, natural] There's a ten o'clock slot. Should I book it?",
    13: "[quietly] Yes.",
    14: "[friendly, natural, reassuring] You're booked for Saturday at ten.",   # v38: statement, no rising end
    15: "[amazed] ...That took three minutes. What is this?",
    16: "[confident, upbeat, brisk] Ree-tell AI lets AI voice agents listen, think, and speak on every call.",   # v41: user line, no dragging; Ree-tell so it is not heard as retail
    17: "And the first one took...",
    18: "[flatly] Let's not talk about the first one.",
}
# natural pacing: the timeline follows the takes (no speed-up). Pause before each line (s); the agent's first line waits
# for two rings; "and it's still not right" runs on from the line before; short replies hold their shot >= MIN_SHOT
START, PAUSE, TAIL, MIN_SHOT = 0.45, 0.45, 1.6, 1.25
PAUSE_BEFORE = {3: 0.22, 8: 2.25, 16: 0.35, 17: 0.30}
TEMPO = {16: 1.15}   # v41: the long Retell line at a brisk talking pace (user: "dont drag the sentences"), pitch unchanged
MAXGAP = {7: 0.55, 8: 0.5, 10: 0.5, 12: 0.5, 14: 0.5}   # keep the beat after "Done." (user: "give it a call too fast")
os.makedirs('vo', exist_ok=True)
L = [dict(who=w, text=t, shot=sh, act=ac) for w, t, sh, ac, _ in SCRIPT]
E = {'fps': FPS, 'lines': L}


def post(url, body, ctype):
    r = urllib.request.Request(url, data=body, headers={'xi-api-key': 'proxy-injected', 'Content-Type': ctype})
    return urllib.request.urlopen(r).read()


def tts(i, who, text):
    import hashlib
    import glob
    key = f'{who}|{VOICES[who]}|{text}' if who == 'A' else f'{who}|{text}'   # v39: the agent's takes are tied to her voice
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
    p = tts(i, l['who'], SAY[i])
    heard = stt(p)
    ok = words(heard) == words(l['text']) or (i == 16 and words(heard) in (['retell', 'ai'], ['re', 'tell', 'ai']))
    a = load(p, tempo=TEMPO.get(i, 1.0), phone=l['who'] == 'A', maxgap=MAXGAP.get(i, 0.30))
    a = a / (np.sqrt(np.mean(a[np.abs(a) > 0.01] ** 2)) + 1e-9) * 0.10     # level every line the same
    if l['who'] == 'A': a *= 0.9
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
