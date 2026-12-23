"""v15: third round of options for 'home screen', 'I love this already', 'more than Instagram'.
11 and 21: the reference's own reading (isolated voice, exact span) re-voiced into Maya with low stability,
so the reference's rise/fall and timing carry over; only takes that keep the reference modulation (corr >= 0.8) are kept.
18: cheerful-excited takes in her voice (no squeal), ranked by how bright/high they are and the 'Ship it' rise-and-drop."""
import sys, json, subprocess, numpy as np
sys.path.append('/tmp/claude-0/-home-user-Claude-code/41d8dec4-f9fb-50bd-ac20-09717ba681f0/scratchpad')
import vcheck as vc, v7takes as V7, v9takes as V9, sts as STS, prosody as P, v14opts as V14
OLD = set(json.load(open('preview/voice_options_key.json')).values()) | set(json.load(open('preview/voice_options2_key.json')).values())


def sts(i, k, model, stab, seed, src):
    out = f'vo/v15/{i:02d}_{k}.mp3'
    P.api(out, f'https://api.elevenlabs.io/v1/speech-to-speech/{P.VOICES["M"]}?output_format=mp3_44100_128',
          {'model_id': model, 'remove_background_noise': 'false', 'seed': str(seed),
           'voice_settings': json.dumps({'stability': stab, 'similarity_boost': 0.95, 'style': 0.0, 'use_speaker_boost': True})}, ('audio', src))
    return out


if __name__ == '__main__':
    import os; os.makedirs('vo/v15', exist_ok=True); res = {}
    for i in (11, 21):
        a, b = V14.REFR[i]; src = f'vo/v15/{i:02d}_ref.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(V9.REFW[a]['start'] - 0.08), '-to', str(V9.REFW[b - 1]['end'] + 0.12),
                        '-i', 'ref/ref_iso.mp3', '-ac', '1', '-ar', '44100', src], check=True)
        c = [sts(i, f'{m[7:10]}_{st}_{sd}', m, st, sd, src) for m in ('eleven_multilingual_sts_v2', 'eleven_english_sts_v2')
             for st, sd in ((0.25, 151), (0.4, 152), (0.4, 153))]
        c2 = [sts(i, f'p2_{n}', 'eleven_english_sts_v2', 0.6, 154, p) for n, p in enumerate(c[:2])]   # second pass: more Maya, same shape
        rows = [(V14.ev(i, p), p) for p in c + c2 if V7.W(V7.heard(p).replace('-', ' ')) == V7.W(STS.WORDS[i])]
        rows = sorted([r for r in rows if r[0][1]['corr'] >= 0.8], key=lambda r: -(r[0][1]['ident'] - max(0, r[0][1]['refspk'] - r[0][1]['ident'])))
        res[i] = rows
    T = ["[cheerful] Oh, I love this already!", "[happy, excited] Oh! I love this already!", "[cheerfully] Ohh, I love this already!",
         "[excited, happy] Oh, I love this already!", "[delighted laugh] Oh, I love this already!"]
    c = [V7.tts('M', {'text': t, 'model_id': 'eleven_v3', 'voice_settings': {'stability': st}, 'seed': sd}) for t in T for st, sd in ((0.0, 161), (0.5, 162))]
    res[18] = sorted([(V14.ev(18, p), p) for p in set(c) - OLD if V7.W(V7.heard(p)) == V7.W(STS.WORDS[18])], key=lambda r: -r[0][0])
    out = {}
    for i in (11, 18, 21):
        print(i, STS.WORDS[i], len(res[i]))
        for (s, d), p in res[i][:6]: print('  ', s, d, p)
        out[i] = [p for _, p in res[i][:4]]
    json.dump(out, open('vo/v15_opts.json', 'w'), indent=1)
