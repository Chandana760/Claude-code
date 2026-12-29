"""More takes for the listening sheet (user: 'a few voices still not correct, give options with the reference'):
a second seed of each tagged take, for every line that has fewer than four usable takes."""
import json, sys
import hvoice as H
from lines_def import LINES
out = {}
for i in range(len(LINES)):
    c = H.candidates(i)
    ok = [p for p in c if H.evaluate(i, p)]
    extra = []
    if len(ok) < 4:
        for t in H.TAGS[i]:
            p = H.tts(LINES[i][0], {'text': t, 'model_id': 'eleven_v3', 'voice_settings': {'stability': 0.5}, 'seed': 202})
            if H.evaluate(i, p): extra.append(p)
        if len(ok) + len(extra) < 4:
            for t in H.TAGS[i]:
                p = H.tts(LINES[i][0], {'text': t, 'model_id': 'eleven_v3', 'voice_settings': {'stability': 0.0}, 'seed': 203})
                if H.evaluate(i, p): extra.append(p)
    out[i] = sorted(ok + extra, key=lambda p: -H.evaluate(i, p)[0])
    print(i, len(out[i]), flush=True)
json.dump(out, open('vo/options.json', 'w'), indent=1)
