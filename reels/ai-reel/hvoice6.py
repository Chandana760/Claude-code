"""Round 6 (user: 'give me all the voices like this, match with the reference'): new takes for every line, then the
options for each line are ranked by how close they are to the reference reading (pitch contour + length)."""
import json, glob, os
import hvoice as H
from lines_def import LINES
NEW = ["[deadpan] {}", "[dry, understated] {}"]
EXTRA9 = ["[matter-of-fact, a little offended] {}", "[dry, plain statement] I was ALREADY in the six weeks.",
          "[flat, patient] {}", "[deadpan, slow] I was already... in the six weeks."]
def refmatch(i, e):
    s, d = e
    if LINES[i][3] is None: return s
    return 2.0 * d['corr'] - 1.5 * abs(__import__('math').log(d['dur'] / d['ref'])) + 1.0 * d['ident']
res = {}
for i, (who, text, _, r, ex) in enumerate(LINES):
    tags = [t.format(text) for t in NEW] + ([t.format(text) for t in EXTRA9] if i == 9 else [])
    cand = set(H.candidates(i)) | set(json.load(open('vo/options.json'))[str(i)])
    if i == 9: cand |= set(glob.glob('vo/sts_09_*.mp3')) | {'vo/C_abed61d1a8.mp3', 'vo/C_35f1a0c574.mp3', 'vo/C_6af7bfd62f.mp3'}
    for t in tags:
        for sd in (301, 302):
            cand.add(H.tts(who, {'text': t, 'model_id': 'eleven_v3', 'voice_settings': {'stability': 0.5}, 'seed': sd}))
    rows = sorted(((refmatch(i, e), p, e[1]) for p in cand for e in [H.evaluate(i, p)] if e), key=lambda x: -x[0])
    res[i] = [(round(a, 3), p, d) for a, p, d in rows]
    print(i, len(rows), [(x[0], x[2].get('corr'), x[2]['dur'], x[2].get('ref')) for x in res[i][:4]], flush=True)
json.dump(res, open('vo/options6.json', 'w'), indent=1)
