"""Voice the subscription reel with ElevenLabs v3 (key injected by the proxy): per-voice settings,
3 takes of the last line (keeps the quietest), overlap for the interruption. Writes vo/, lines.json, dialogue.wav."""
import json, os, re, subprocess, urllib.request, importlib.util
import numpy as np
VOICES = {'M': 'dzZghL9aPTcCifX82myZ', 'C': 'K6tqiJ0lVwyTVpsyAgQq', 'N': 'cgSgspJ2msm6clMCkdW9'}
# v3 stability takes 0 (creative) / 0.5 (natural) / 1 (robust)
SET = {'M': {'stability': 0.0, 'style': 0.38, 'speed': 1.05},
       'C': {'stability': 1.0, 'style': 0.05, 'speed': 0.9},
       'N': {'stability': 0.5, 'style': 0.2, 'speed': 1.1}}
SPEED = {15: 0.85, 14: 1.0, 12: 1.0}
TAKES = {15: 3, 0: 3, 2: 3, 4: 3, 5: 3, 6: 3, 8: 3, 9: 3, 10: 3, 11: 3, 13: 3}
QUIET = {15}
TEMPO = {'C': 1.12, 'N': 1.1, 'M': 1.06, 15: 1.0, 11: 1.0, 14: 1.05}   # reference pace (pitch kept)
FPS, SR = 24, 44100
sp = importlib.util.spec_from_file_location('s', 'script.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
CAPTION = lambda t: re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', t)).strip().lstrip('.').strip()
os.makedirs('vo2', exist_ok=True)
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
        vs = dict(SET[who]); vs['speed'] = SPEED.get(i, vs['speed'])
        body = json.dumps({'text': text, 'model_id': 'eleven_v3', 'voice_settings': vs}).encode()
        req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICES[who]}?output_format=mp3_44100_128',
                                     data=body, headers={'xi-api-key': 'proxy', 'Content-Type': 'application/json'})
        open(path, 'wb').write(urllib.request.urlopen(req).read())
    tempo = TEMPO.get(i, TEMPO.get(who, 1.0))
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-af', f'atempo={tempo}', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    nz = np.where(np.abs(a) > 0.012)[0]
    return a[max(0, nz[0] - 800): nz[-1] + 2000]

t = 0.4; clips = []; lines = []
for i, (who, text, shot, act, pause) in enumerate(m.SCRIPT):
    takes = [get(f'vo2/{i:02d}_{who}_{k}.mp3', who, TTS.get(i, text), i) for k in range(TAKES.get(i, 1))]
    if i in QUIET:
        a = min(takes, key=lambda x: np.sqrt(np.mean(x ** 2)) * len(x) ** 0.25)   # quietest, flattest take
    else:
        a = max(takes, key=lambda x: f0med(x) / (len(x) / SR) ** 0.3)            # most energetic: highest pitch, quickest
    print(i, who, [f'{f0med(x):.0f}Hz/{len(x)/SR:.2f}s' for x in takes])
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
