"""Round 2 takes for the lines that follow the reference worst (hour reel), made once and cached in vo/.
 - short Claude words ("When?", "Oh.", "Making.") and "Because you didn't want them to wait": the reference reading
   re-voiced again with other settings (multilingual + English speech-to-speech, steadier), and his low steady
   multilingual v2 voice;
 - her long lines (0, 4) and her last line: quicker deliveries (the reference says them faster);
 - partial matches: the matching half re-voiced from the reference, joined to a take of the new words
   (4: "They want an update." + "Just make a first version."; 14: "...three hours." + "They know.")."""
import json, os, subprocess, numpy as np
import hvoice as H
from hvoice import tts, LINES, REFW
C_LOW = {'stability': 0.85, 'similarity_boost': 0.9, 'style': 0.0, 'use_speaker_boost': True, 'speed': 0.95}


def sts2(i, model, stab, seed, src=None, tag=''):
    who = LINES[i][0]; out = f'vo/sts2_{i:02d}{tag}_{model[7:10]}_{stab}_{seed}.mp3'
    if not os.path.exists(out):
        body, ct = H._form({'model_id': model, 'remove_background_noise': 'false', 'seed': str(seed),
                            'voice_settings': json.dumps({'stability': stab, 'similarity_boost': 0.95, 'style': 0.0, 'use_speaker_boost': True})},
                           ('audio', src or H.ref_wav(i), 'audio/wav'))
        open(out, 'wb').write(H._post(f'https://api.elevenlabs.io/v1/speech-to-speech/{H.VOICES[who]}?output_format=mp3_44100_128', body, ct))
    return out


def ref_span(a, b, out):
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(REFW[a]['start'] - 0.08), '-to', str(REFW[b - 1]['end'] + 0.12),
                        '-i', 'ref/ref_iso.mp3', '-ac', '1', '-ar', '44100', out], check=True)
    return out


def words_span(p):
    w = [x for x in json.load(open(p + '.words.json'))['words'] if x['type'] == 'word']; return w[0]['start'], w[-1]['end']


def join(a, b, gap, out):
    """two takes (spoken words only) joined with a natural gap, levelled the same"""
    if os.path.exists(out): return out
    H.heard(a); H.heard(b)
    parts = []
    for p in (a, b):
        s, e = words_span(p)
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(max(0, s - 0.04)), '-to', str(e + 0.1), '-i', p, '-f', 'f32le', '-ac', '1', '-ar', '44100', '-'],
                             capture_output=True).stdout
        x = np.frombuffer(raw, np.float32).copy(); x /= (np.sqrt(np.mean(x[np.abs(x) > 0.01] ** 2)) + 1e-9); parts.append(x * 0.1)
    y = np.concatenate([parts[0], np.zeros(int(gap * 44100), np.float32), parts[1]])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '44100', '-ac', '1', '-i', '-', '-b:a', '192k', out],
                   input=(np.clip(y, -1, 1)).tobytes(), check=True)
    return out


def v3(i, texts, seeds=(301, 302)):
    return [tts(LINES[i][0], {'text': t, 'model_id': 'eleven_v3', 'voice_settings': {'stability': st}, 'seed': sd})
            for t in texts for st, sd in ((0.5, seeds[0]), (0.0, seeds[1]))]


def round2(i):
    c = []
    if i in (1, 3, 9, 12, 16):
        c += [sts2(i, m, st, sd) for m, st, sd in (('eleven_multilingual_sts_v2', 0.6, 311), ('eleven_english_sts_v2', 0.75, 312), ('eleven_multilingual_sts_v2', 0.8, 313))]
        c += [tts('C', {'text': LINES[i][1], 'model_id': 'eleven_multilingual_v2', 'voice_settings': C_LOW, 'seed': sd}) for sd in (314, 315)]
    if i == 3: c += v3(3, ["[realizing, quietly] Oh.", "[flat] ...Oh."])
    if i == 9: c += v3(9, ["[flat, quiet] ...Making."])
    if i == 0: c += v3(0, ["[quickly, exasperated] Claude, I said the strategy deck would be ready in an hour.",
                           "[fast, annoyed] Claude. I said the strategy deck would be ready in an hour."])
    if i == 4:
        c += v3(4, ["[quickly, stressed] They want an update. Just make a first version."])
        a = sts2(4, 'eleven_english_sts_v2', 0.5, 321, ref_span(12, 16, 'vo/ref_04a.wav'), 'a')
        for b in v3(4, ["[tired] Just make a first version."], (322, 323)):
            c.append(join(a, b, 0.32, f'vo/join04_{os.path.basename(b)[:-4]}.mp3'))
    if i == 14:
        b = sts2(14, 'eleven_english_sts_v2', 0.5, 331, ref_span(61, 63, 'vo/ref_14b.wav'), 'b')
        for a in v3(14, ["[calm] You've been working on it for three hours."], (332, 333)):
            c.append(join(a, b, 0.30, f'vo/join14_{os.path.basename(a)[:-4]}.mp3'))
    if i == 20: c += v3(20, ["[helpfully] So... want me to write an honest update?"[0:0] + "[curious] Want me to write an honest update?", "Want me to write an honest update?"])
    if i == 22: c += [tts('C', {'text': LINES[22][1], 'model_id': 'eleven_multilingual_v2', 'voice_settings': C_LOW, 'seed': sd}) for sd in (341, 342)]
    if i == 23: c += v3(23, ["[quickly] Maybe not that honest.", "[wincing] Maybe... not that honest."])
    return c


if __name__ == '__main__':
    import sys
    out = {}
    for i in [int(x) for x in sys.argv[1:]]:
        rows = sorted([(e, p) for p in round2(i) for e in [H.evaluate(i, p)] if e], key=lambda r: -r[0][0])
        print(i, LINES[i][1], len(rows))
        for (s, d), p in rows[:4]: print('    ', s, d, p)
        out[i] = [p for _, p in rows[:3]]
    json.dump(out, open('vo/round2.json', 'w'), indent=1)
