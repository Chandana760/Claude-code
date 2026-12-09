"""Voice the script with ElevenLabs (key injected by the proxy) and write vo.mp3 + timing.json.
timing.json: per-word start/end (seconds), scene index, accent flag; plus mouth envelope per frame (30 fps)."""
import json, re, base64, urllib.request, subprocess, pathlib
import numpy as np
here = pathlib.Path(__file__).parent
S = json.loads((here / 'script.json').read_text())
words = []  # (display word, accent, scene)
for si, sc in enumerate(S['scenes']):
    for tok in re.findall(r'\*[^*]+\*|\S+', sc['text']):
        acc = tok.startswith('*')
        for w in tok.strip('*').split():
            words.append({'w': w, 'accent': acc, 'scene': si})
full = '  '.join(sc['text'].replace('*', '') for sc in S['scenes'])
full = full.replace('myaccount.google.com', 'my account dot google dot com').replace('MP4', 'M P 4').replace('LOGO', '"logo"')
body = json.dumps({'text': full, 'model_id': 'eleven_multilingual_v2',
                   'voice_settings': {'stability': 0.45, 'similarity_boost': 0.8, 'style': 0.35, 'speed': 1.08}}).encode()
req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{S['voice']}/with-timestamps?output_format=mp3_44100_128",
                             data=body, headers={'Content-Type': 'application/json', 'xi-api-key': 'dummy'})
r = json.load(urllib.request.urlopen(req, timeout=180))
(here / 'vo.mp3').write_bytes(base64.b64decode(r['audio_base64']))
al = r['alignment']; chars = al['characters']; st = al['character_start_times_seconds']; en = al['character_end_times_seconds']
# spoken words from alignment
spoken = []; cur = None
for c, a, b in zip(chars, st, en):
    if c.isspace():
        if cur: spoken.append(cur); cur = None
    else:
        if not cur: cur = {'t': '', 's': a}
        cur['t'] += c; cur['e'] = b
if cur: spoken.append(cur)
# map display words to spoken words (spoken has expansions like "my account dot google dot com")
expand = {'myaccount.google.com,': 6, 'MP4': 3}
i = 0
for w in words:
    n = expand.get(w['w'], 1)
    seg = spoken[i:i + n]; i += n
    w['s'], w['e'] = seg[0]['s'], seg[-1]['e']
assert i == len(spoken), (i, len(spoken))
# mouth envelope
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(here / 'vo.mp3'), '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
hop = 16000 // 30
env = [float(np.sqrt(np.mean(x[k:k + hop] ** 2))) for k in range(0, len(x), hop)]
m = np.percentile(env, 95) or 1
env = [round(min(1, e / m), 3) for e in env]
dur = len(x) / 16000
(here / 'timing.json').write_text(json.dumps({'duration': dur, 'words': words, 'mouth': env, 'scenes': S['scenes']}))
print('duration', round(dur, 2), 'words', len(words))
for si in range(len(S['scenes'])):
    ws = [w for w in words if w['scene'] == si]; print(si, round(ws[0]['s'], 2), round(ws[-1]['e'], 2))
