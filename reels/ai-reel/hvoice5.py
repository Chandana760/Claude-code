"""Line 9 'I was already in the six weeks.' modelled on the reference reading (user): the reference's own
"I was already in the" + a short "six weeks." (from our takes), joined, then re-voiced as Claude (speech-to-speech),
so the whole line carries the reference's delivery in Claude's voice."""
import json, subprocess, os
import hvoice as H
W = H.REFW
a0, a1 = W[30]['start'] - 0.06, W[34]['end'] + 0.02          # "I was already in the"
SRC = {'m1': 'vo/M_235c7b5bde.mp3', 'm2': 'vo/M_3d07ee7e6e.mp3', 'c1': 'vo/C_c17d5f7cee.mp3'}
def words_span(p, first, last):
    w = [x for x in json.load(open(p + '.words.json'))['words'] if x['type'] == 'word']
    i = [k for k, x in enumerate(w) if x['text'].lower().strip('.,') == first][-1]
    j = [k for k, x in enumerate(w) if x['text'].lower().strip('.,') == last][-1]
    return w[i]['start'] - 0.04, w[j]['end'] + 0.12
out = []
for tag, p in SRC.items():
    H.heard(p)
    s0, s1 = words_span(p, 'six', 'weeks')
    comp = f'vo/ref_join09_{tag}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a0), '-to', str(a1), '-i', 'ref/ref_iso.mp3', '-ss', str(s0), '-to', str(s1), '-i', p,
                    '-filter_complex', '[0:a]aformat=sample_rates=44100:channel_layouts=mono,loudnorm=I=-20[a];[1:a]aformat=sample_rates=44100:channel_layouts=mono,loudnorm=I=-20[b];[a]apad=pad_dur=0.05[a2];[a2][b]concat=n=2:v=0:a=1',
                    '-ar', '44100', comp], check=True)
    for stab, seed in ((0.4, 501), (0.6, 502)):
        o = f'vo/sts_09_{tag}_{stab}_{seed}.mp3'
        if not os.path.exists(o):
            body, ct = H._form({'model_id': 'eleven_english_sts_v2', 'remove_background_noise': 'false', 'seed': str(seed),
                                'voice_settings': json.dumps({'stability': stab, 'similarity_boost': 0.95, 'style': 0.0, 'use_speaker_boost': True})},
                               ('audio', comp, 'audio/wav'))
            open(o, 'wb').write(H._post(f'https://api.elevenlabs.io/v1/speech-to-speech/{H.VOICES["C"]}?output_format=mp3_44100_128', body, ct))
        e = H.evaluate(9, o)
        print(o, repr(H.heard(o)), e, flush=True)
        if e: out.append((e[0], o))
json.dump(sorted(out, reverse=True), open('vo/line09_sts.json', 'w'), indent=1)
