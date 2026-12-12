"""Lines with the reference video's own delivery: words the script shares with the reference are the reference performance
itself; words that differ come from a take with the script's words, each word stretched and pitched like the reference word
it replaces (Praat PSOLA). The joined line is re-voiced as Maya / Claude with ElevenLabs speech-to-speech
(the same way "Give me a minute" was made). Results cached in vo/sp/."""
import numpy as np, parselmouth
from parselmouth.praat import call
from prosody_transfer import words_of, revoice, RANGE, REF_ISO, SYL
SR = 22050
# piece: ('R', t0, t1) reference audio | ('T', our word index, (ref t0, ref t1) or None to keep the take's own reading)
PLAN = {
    0: ('M', 'vo/aud2/00_0.mp3', [('T', 0, (0.42, 0.80)), ('S', 0.40), ('T', 1, (1.24, 1.40)), ('T', 2, (1.40, 1.51)), ('T', 3, (1.51, 1.76)), ('T', 4, (1.76, 1.84)), ('T', 5, (1.84, 2.02))]),
    1: ('C', 'vo/aud2/01_2.mp3', [('R', 2.46, 2.92), ('T', 1, (2.92, 3.43)), ('R', 3.43, 3.84)]),
    2: ('M', 'vo/aud2/02_2.mp3', [('T', 0, (4.24, 4.50)), ('T', 1, (4.50, 4.71)), ('R', 4.71, 5.25), ('T', 4, (5.25, 5.50)),
                                  ('R', 5.50, 6.36), ('T', 6, (6.36, 6.54)), ('T', 7, (6.54, 6.72)), ('T', 8, (6.72, 6.99)), ('R', 6.99, 7.85)]),
    7: ('M', 'vo/aud2/07_2.mp3', [('R', 29.20, 30.10), ('S', 0.40), ('T', 2, (30.45, 30.72)), ('T', 3, (30.72, 31.34)), ('R', 31.34, 32.66)]),
    # "team effort" has no reference line: two options in Claude's own reference deliveries
    8: ('C', 'vo/aud2/08_2.mp3', [('T', 0, (2.50, 2.70)), ('T', 1, (2.70, 2.92)), ('T', 2, (2.92, 3.02)), ('T', 3, (3.02, 3.12)),
                                  ('T', 4, (3.12, 3.20)), ('T', 5, (3.20, 3.43)), ('T', 6, (3.43, 3.80))]),     # like "That's Hamza's job."
    18: ('C', 'vo/aud2/08_2.mp3', [('T', 0, (8.40, 8.52)), ('T', 1, (8.52, 8.60)), ('T', 2, (8.60, 8.66)), ('T', 3, (8.66, 8.72)),
                                   ('T', 4, (8.72, 8.78)), ('T', 5, (8.78, 8.90)), ('T', 6, (8.90, 9.12))]),    # like "Give me a minute."
    9: ('M', 'vo/aud2/09_2.mp3', [('T', 0, None), ('T', 1, None), ('S', 0.12), ('R', 33.00, 34.00), ('T', 5, (34.00, 34.32)),
                                  ('R', 34.32, 34.83), ('T', 7, None), ('T', 8, None), ('R', 34.83, 35.40)]),
}

nm = lambda i: i if isinstance(i, str) else f'{i:02d}'
GAIN = {}   # line 0: same pitch shape, a little gentler, so speech-to-speech hears the words clearly
MED = {}

def piece_T(snd, ours, run, rpitch, lo, hi, gain=1.0, med=None):
    """consecutive script words [(word index, reference span or None)] processed as ONE stretch of the take (no gaps between them)"""
    k0, k1 = run[0][0], run[-1][0]
    a = (ours[k0 - 1]['end'] + ours[k0]['start']) / 2 if k0 > 0 else ours[k0]['start'] - 0.04
    b = (ours[k1]['end'] + ours[k1 + 1]['start']) / 2 if k1 + 1 < len(ours) else ours[k1]['end'] + 0.08
    part = snd.extract_part(max(0, a), min(snd.duration, b), parselmouth.WindowShape.RECTANGULAR, 1, False)
    D = part.duration
    man = call(part, 'To Manipulation', 0.01, lo, hi)
    pt = call(man, 'Extract pitch tier'); dt = call('Create DurationTier', 'd', 0, D)
    for n, (k, span) in enumerate(run):
        w0 = max(0.0, ((ours[k - 1]['end'] + ours[k]['start']) / 2 if n > 0 else ours[k]['start']) - a)
        w1 = min(D, ((ours[k]['end'] + ours[k + 1]['start']) / 2 if n + 1 < len(run) else ours[k]['end']) - a)
        if span is None or w1 <= w0: continue
        r0, r1 = span
        call(pt, 'Remove points between', w0, w1)
        for t in np.arange(w0, w1, 0.01):
            f = call(rpitch, 'Get value at time', r0 + (t - w0) / (w1 - w0) * (r1 - r0), 'Hertz', 'Linear')
            if f == f and f > 0: call(pt, 'Add point', t, med * (f / med) ** gain if med else f)
        fac = float(np.clip((r1 - r0) / (w1 - w0), 0.85, 1.2))   # pace of the reference, but never squeezed unclear
        call(dt, 'Add point', w0 + 0.001, fac); call(dt, 'Add point', w1 - 0.001, fac)
    if call(dt, 'Get number of points') == 0: call(dt, 'Add point', D / 2, 1.0)
    call([pt, man], 'Replace pitch tier'); call([man, dt], 'Replace duration tier')
    out = call(man, 'Get resynthesis (overlap-add)').values[0].copy()
    f = min(len(out) // 4, int(0.012 * SR)); out[:f] *= np.linspace(0, 1, f); out[-f:] *= np.linspace(1, 0, f)
    return out

def build(i):
    who, base, pieces = PLAN[i]; lo, hi = RANGE[who]
    snd = call(parselmouth.Sound(base).convert_to_mono(), 'Resample', SR, 50)
    ref = call(parselmouth.Sound(REF_ISO).convert_to_mono(), 'Resample', SR, 50)
    rpitch = ref.to_pitch(0.01, lo, hi)
    ours = words_of(base)
    spans = [(p[1], p[2]) for p in pieces if p[0] == 'R'] + [p[2] for p in pieces if p[0] == 'T' and p[2]]
    ref_rms = np.sqrt(np.mean(ref.extract_part(min(a for a, _ in spans), max(b for _, b in spans)).values ** 2))
    grouped = []
    for p in pieces:
        if p[0] == 'T' and grouped and grouped[-1][0] == 'TT': grouped[-1][1].append((p[1], p[2]))
        elif p[0] == 'T': grouped.append(('TT', [(p[1], p[2])]))
        else: grouped.append(p)
    out = []
    for p in grouped:
        if p[0] == 'R':
            s = ref.extract_part(p[1], p[2], parselmouth.WindowShape.RECTANGULAR, 1, False).values[0].copy()
            f = int(0.012 * SR); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
        elif p[0] == 'S':
            s = np.zeros(int(p[1] * SR))
        else:
            s = piece_T(snd, ours, p[1], rpitch, lo, hi, GAIN.get(i, 1.0), MED.get(i))
            s = s * ref_rms / max(1e-6, np.sqrt(np.mean(s[np.abs(s) > 0.01 * np.abs(s).max()] ** 2)) * 0.8)
        out.append(s)
    full = np.concatenate(out); full = full / max(1.0, np.abs(full).max() / 0.95)
    path = f'vo/sp/{nm(i)}_guide.wav'; parselmouth.Sound(full, SR).save(path, 'WAV')
    return path

if __name__ == '__main__':
    for i in PLAN:
        g = build(i); print(i, revoice(PLAN[i][0], g, f'vo/sp/{nm(i)}.mp3'), [w['text'] for w in words_of(f'vo/sp/{nm(i)}.mp3')])
