"""Round 3: Claude's 'When?' and 'Making...' lines, closer to the reference: the first one bright and over-excited
(the reference rises to ~300 Hz), 'Making progress.' deflating, '...Making.' quiet and defeated."""
import json, parselmouth, numpy as np
from hvoice import tts, heard, LINES
T3 = {
  1: ["[innocent, curious] When?", "[quick, innocent] When?"],
  5: ["[very excited, overly cheerful] Making great progress! Nearly there!", "[bright, chirpy, enthusiastic] Making great progress! Nearly there!"],
  7: ["[losing confidence] Making progress.", "[deflating, less sure] Making... progress."],
  9: ["[quietly, defeated] Making.", "[small voice, giving up] ...Making."],
}
out = {}
for i, texts in T3.items():
    out[i] = []
    for t in texts:
        for stab, sd in ((0.0, 401), (0.5, 402)):
            p = tts('C', {'text': t, 'model_id': 'eleven_v3', 'voice_settings': {'stability': stab}, 'seed': sd})
            s = parselmouth.Sound(p).convert_to_mono(); f = s.to_pitch(pitch_floor=60, pitch_ceiling=420).selected_array['frequency']; f = f[f > 0]
            h = heard(p)
            out[i].append({'file': p, 'text': t, 'stab': stab, 'heard': h, 'f0_p10': float(np.percentile(f, 10)), 'f0_p90': float(np.percentile(f, 90)), 'dur': s.duration})
            print(i, p, stab, repr(h), '%.0f-%.0f Hz %.2fs' % (out[i][-1]['f0_p10'], out[i][-1]['f0_p90'], s.duration), flush=True)
json.dump(out, open('vo/round3.json', 'w'), indent=1)
