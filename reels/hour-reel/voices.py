import os
"""Timeline for the 'one hour' reel: the picked take for every line (vo/pick.json, made by hvoice.py), at natural speed,
each line starting after the same pause as in the reference (measured from its transcript). Every line levelled the same.
Writes dialogue.wav and lines.json (t, d, 24 fps mouth envelope)."""
import json, subprocess, re
import numpy as np
from script import SCRIPT
import hvoice as H
SR, FPS = 44100, 24
PICK = {int(k): v for k, v in json.load(open('vo/pick.json')).items()}
START, TAIL = 0.46, 1.6
# pause before each line, from the reference (lines 21/22 have no reference line: same beat as their neighbours)
PAUSE_BEFORE = {1: 0.68, 2: 0.66, 3: 1.22, 4: 0.90, 5: 0.60, 6: 0.64, 7: 0.80, 8: 0.66, 9: 1.10, 10: 0.68, 11: 1.52, 12: 0.60,
                13: 0.92, 14: 0.58, 15: 0.62, 16: 0.66, 17: 0.86, 18: 0.58, 19: 0.60, 20: 0.86, 21: 0.60, 22: 0.62, 23: 1.10}
MAXGAP = {}


def squeeze(a, maxgap=0.35):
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


def load(p, maxgap):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).copy()
    w = [x for x in json.load(open(p + '.words.json'))['words'] if x['type'] == 'word']   # keep the spoken words only:
    a = a[max(0, int((w[0]['start'] - 0.06) * SR)): int((w[-1]['end'] + 0.15) * SR)].copy()   # no breaths/silence at the ends
    a = squeeze(a, maxgap)
    a[:200] *= np.linspace(0, 1, 200); a[-1200:] *= np.linspace(1, 0, 1200)
    return a / (np.sqrt(np.mean(a[np.abs(a) > 0.01] ** 2)) + 1e-9) * 0.10


L = [dict(who=w, text=t, shot=sh, act=ac) for w, t, sh, ac, _ in SCRIPT]
takes = [load(PICK[i], MAXGAP.get(i, 0.35)) for i in range(len(L))]
t = START
for i, l in enumerate(L):
    if i: t = L[i - 1]['t'] + len(takes[i - 1]) / SR + PAUSE_BEFORE.get(i, 0.6)
    l['t'] = round(t, 3)
if os.path.exists('vo/timeline_lock.json'):          # keep every line where it was (re-voiced lines fit their slot)
    for l, lt in zip(L, json.load(open('vo/timeline_lock.json'))): l['t'] = lt
TOTAL = round(L[-1]['t'] + len(takes[-1]) / SR + TAIL, 2)
mix = np.zeros(int(TOTAL * SR) + 1, np.float32); rep = []
for i, l in enumerate(L):
    a = takes[i]; s0 = int(l['t'] * SR); mix[s0:s0 + len(a)] += a
    hop = SR // FPS; env = [float(np.sqrt(np.mean(a[k:k + hop] ** 2))) for k in range(0, len(a), hop)]; mx = max(env) or 1
    l['d'] = round(len(a) / SR, 3); l['env'] = [round(min(1.0, e / mx * 1.25), 3) for e in env]
    ok = H.W(H.heard(PICK[i])) == H.W(l['text'])
    rep.append(f"{i:2d} {l['who']} t={l['t']:6.2f} d={l['d']:5.2f} {'OK ' if ok else 'STT?'} {H.heard(PICK[i])}  [{PICK[i]}]")
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', 'dialogue.wav'], input=pcm)
json.dump({'fps': FPS, 'lines': L, 'duration': TOTAL}, open('lines.json', 'w'))
print('\n'.join(rep)); print('TOTAL', TOTAL)
