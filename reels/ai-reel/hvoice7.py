"""Round 7 (user: lines 7, 8, 10, 11, 12 'not good'; line 1 picked but 'feels like talking from nose').
New takes: the reference reading re-voiced with other settings (keeps the reference's timing and melody),
and fresh text takes with new directions. Ranked by closeness to the reference."""
import json, os, math
import hvoice as H
from lines_def import LINES
DIRS = {
  0: ["[tired, low warm voice] {}", "[sighs, chest voice] Claude... the client asked for an estimate.", "[weary, relaxed] {}"],
  6: ["[annoyed, quoting the client] He said, \"Why not use AI? Make it faster.\"", "[exasperated] {}", "[tired, mimicking him] He said... \"Why not use AI? Make it faster.\""],
  7: ["[dry, after a beat] I'm the AI.", "[matter-of-fact, slightly offended] I'm the AI.", "[pause] ... I'm... the AI."],
  9: ["[dry, a little hurt] I was already IN the six weeks.", "[matter-of-fact] I was already in the six weeks.", "[deadpan, stating the obvious] I was already in the six weeks."],
  10: ["[sighs] I know.", "[resigned, softly] I know.", "[tired, flat] I know."],
  11: ["[curious, calm] What does he want?", "[dry] So what does he want?", "[sincere, calm] What does he want?"],
}
def sts2(i, model, stab, seed, src=None):
    who = LINES[i][0]; out = f'vo/sts7_{i:02d}_{model[-6:]}_{stab}_{seed}.mp3'
    if not os.path.exists(out):
        body, ct = H._form({'model_id': model, 'remove_background_noise': 'true', 'seed': str(seed),
                            'voice_settings': json.dumps({'stability': stab, 'similarity_boost': 1.0, 'style': 0.0, 'use_speaker_boost': True})},
                           ('audio', src or H.ref_wav(i), 'audio/wav'))
        open(out, 'wb').write(H._post(f'https://api.elevenlabs.io/v1/speech-to-speech/{H.VOICES[who]}?output_format=mp3_44100_128', body, ct))
    return out
def refmatch(i, e):
    s, d = e
    return 2.0 * d.get('corr', 0) - 1.5 * abs(math.log(d['dur'] / d['ref'])) + 1.0 * d['ident'] if 'ref' in d else s
res = {}
if __name__ != "__main__": DIRS = {}
for i, texts in DIRS.items():
    who, text, _, r, ex = LINES[i]
    cand = []
    for t in texts:
        for sd in (401, 402):
            cand.append(H.tts(who, {'text': t.format(text), 'model_id': 'eleven_v3', 'voice_settings': {'stability': 0.5}, 'seed': sd}))
    if ex:
        for model, stab, sd in (('eleven_english_sts_v2', 0.8, 411), ('eleven_multilingual_sts_v2', 0.5, 412), ('eleven_multilingual_sts_v2', 0.8, 413)):
            cand.append(sts2(i, model, stab, sd))
    rows = []
    for p in cand:
        e = H.evaluate(i, p)
        print(i, p, repr(H.heard(p)), e and (round(refmatch(i, e), 2), e[1]), flush=True)
        if e: rows.append((round(refmatch(i, e), 3), p))
    res[i] = sorted(rows, reverse=True)
json.dump(res, open('vo/options7.json', 'w'), indent=1)
