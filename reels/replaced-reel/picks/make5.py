"""Round 5 for the ending. The reference's "Not today" starts low (~185 Hz) and lifts up on the last word
(~300 Hz) and stays up: a playful, teasing sing-song, not a falling statement. Generate several takes and
keep the four whose pitch rises most from the start to the end."""
import json, subprocess, urllib.request, numpy as np
SR = 44100
VID = 'dzZghL9aPTcCifX82myZ'
TEXTS = ["[playful, teasing, sing-song, voice lifting at the end] Only when you hit your limit~",
         "[teasing, light, playful lilt] Only when you hit your limit!",
         "[cheeky, sing-song] Only when you hit your li-mit.",
         "[playfully teasing, smiling, rising tone] Only when you hit your limit.",
         "[sing-song, teasing, light] Only when you hit... your limit~",
         "[playful, smiling, upbeat lilt] Only when you hit your limit!"]
def contour(x):
    out = []
    for k in range(0, len(x) - 1800, 1100):
        w = x[k:k + 1800] - x[k:k + 1800].mean()
        if np.sqrt(np.mean(w ** 2)) < 0.02: continue
        c = np.correlate(w, w, 'full')[len(w) - 1:]; lo, hi = SR // 500, SR // 140; j = lo + np.argmax(c[lo:hi])
        if c[j] > 0.35 * c[0]: out.append(SR / j)
    return out
res = []
for k, t in enumerate(TEXTS):
    p = f'picks/line23_limit_e_raw{k + 1}.mp3'
    body = json.dumps({'text': t, 'model_id': 'eleven_v3', 'voice_settings': {'stability': 0.5}}).encode()
    r = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VID}?output_format=mp3_44100_128', data=body,
                               headers={'xi-api-key': 'x', 'Content-Type': 'application/json'})
    open(p, 'wb').write(urllib.request.urlopen(r).read())
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32)
    f = contour(a); n = len(f)
    lift = (np.median(f[-n // 3:]) / np.median(f[:n // 3])) if n > 6 else 0
    res.append((lift, k, a)); print(k + 1, round(lift, 2), round(len(a) / SR, 2), [int(v) for v in f[::3]])
res.sort(key=lambda r: -r[0])
out = []
for i, (lift, k, a) in enumerate(res[:4]):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'picks/line23_limit_e_raw{k + 1}.mp3', f'picks/line23_limit_e_{i + 1}.mp3'])
    out += [a, np.zeros(int(1.5 * SR), np.float32)]
    print('choice', i + 1, '= raw', k + 1, 'lift', round(lift, 2))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '160k', 'picks/line23_limit_e_choices.mp3'], input=np.concatenate(out).tobytes())
