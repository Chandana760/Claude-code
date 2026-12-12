"""Give each unapproved line the reference video's delivery (pitch movement, timing, pauses), with the user's own words.
1. base take with the script's words (vo/aud2), word times from ElevenLabs speech-to-text
2. words grouped against the reference's words; each group is stretched to the reference group's length
   (more syllables -> proportionally longer) and given the reference group's pitch curve (Praat PSOLA)
3. groups joined with the reference's own pauses
4. the guide is re-voiced in Maya's / Claude's voice with ElevenLabs speech-to-speech, so it sounds natural
Lines whose words equal the reference ("Give me a minute") are re-voiced straight from the reference.
Every API result is cached in vo/pt/."""
import json, os, uuid, urllib.request, numpy as np, parselmouth
from parselmouth.praat import call
REF_ISO = 'ref_iso.mp3'
VOICES = {'M': 'dzZghL9aPTcCifX82myZ', 'C': 'K6tqiJ0lVwyTVpsyAgQq'}
RANGE = {'M': (120, 600), 'C': (60, 300)}
STT_REF = '/tmp/claude-0/-home-user-Claude-code/41d8dec4-f9fb-50bd-ac20-09717ba681f0/scratchpad/designer/ref_stt.json'
# line: (speaker, base take, [(our words, reference words)] ), words given as counts in order
PLAN = {
    0: ('M', 'vo/aud2/00_2.mp3', [(1, 1), (2, 2), (3, 1)]),
    1: ('C', 'vo/aud2/01_2.mp3', [(1, 1), (1, 1), (1, 1)]),
    2: ('M', 'vo/aud2/02_2.mp3', [(4, 3), (1, 1), (1, 1), (3, 2), (1, 2)]),
    7: ('M', 'vo/aud2/07_2.mp3', [(2, 2), (2, 3), (3, 3)]),
    8: ('C', 'vo/aud2/08_2.mp3', [(2, 1), (4, 1), (1, 1)]),   # no reference line: Claude's calm "With Higgsfield MCP" delivery
    9: ('M', 'vo/aud2/09_2.mp3', [(2, 0), (3, 3), (2, 2), (3, 1)]),
}
REF_WORDS = {0: (0, 4), 1: (4, 7), 2: (7, 16), 7: (32, 40), 8: (24, 27), 9: (40, 46)}   # word index range in the reference transcript
EXACT = {3: ('C', 8.36, 9.16)}                                              # same words as the reference: re-voice it directly
SYL = lambda w: max(1, sum(1 for k, c in enumerate(w.lower()) if c in 'aeiouy' and (k == 0 or w.lower()[k - 1] not in 'aeiouy')) - (w.lower().endswith('e') and len(w) > 3))

def api(path, url, fields, file_field=None):
    if os.path.exists(path): return path
    bnd = uuid.uuid4().hex; body = b''
    for k, v in fields.items(): body += f'--{bnd}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    if file_field:
        name, fp = file_field
        body += f'--{bnd}\r\nContent-Disposition: form-data; name="{name}"; filename="{os.path.basename(fp)}"\r\nContent-Type: audio/wav\r\n\r\n'.encode() + open(fp, 'rb').read() + b'\r\n'
    body += f'--{bnd}--\r\n'.encode()
    r = urllib.request.Request(url, data=body, headers={'xi-api-key': 'proxy-injected', 'Content-Type': f'multipart/form-data; boundary={bnd}'})
    open(path, 'wb').write(urllib.request.urlopen(r).read()); return path

def words_of(audio):
    j = api(audio + '.words.json', 'https://api.elevenlabs.io/v1/speech-to-text', {'model_id': 'scribe_v1'}, ('file', audio))
    return [w for w in json.load(open(j))['words'] if w['type'] == 'word']

def revoice(who, wav, out):
    return api(out, f'https://api.elevenlabs.io/v1/speech-to-speech/{VOICES[who]}?output_format=mp3_44100_128',
               {'model_id': 'eleven_multilingual_sts_v2', 'remove_background_noise': 'false',
                'voice_settings': json.dumps({'stability': 0.5, 'similarity_boost': 0.85, 'style': 0.0, 'use_speaker_boost': True})},
               ('audio', wav))

def guide(i):
    who, base, groups = PLAN[i]
    lo, hi = RANGE[who]
    snd = parselmouth.Sound(base).convert_to_mono(); snd = call(snd, 'Resample', 22050, 50)
    ours = words_of(base)
    ref_all = [w for w in json.load(open(STT_REF))['words'] if w['type'] == 'word']
    refw = ref_all[REF_WORDS[i][0]:REF_WORDS[i][1]]
    rsnd = parselmouth.Sound(REF_ISO).convert_to_mono()
    rpitch = rsnd.to_pitch(0.01, lo, hi)
    out, a, b, prev_ref_end = [], 0, 0, None
    for n_ours, n_ref in groups:
        ow = ours[a:a + n_ours]; a += n_ours
        t0, t1 = ow[0]['start'], ow[-1]['end']
        part = snd.extract_part(max(0, t0 - 0.02), min(snd.duration, t1 + 0.04), parselmouth.WindowShape.HANNING, 1, False)
        D = part.duration
        man = call(part, 'To Manipulation', 0.01, lo, hi)
        if n_ref:
            rw = refw[b:b + n_ref]; b += n_ref
            r0, r1 = rw[0]['start'], rw[-1]['end']
            so, sr = sum(SYL(w['text']) for w in ow), sum(SYL(w['text']) for w in rw)
            target = (r1 - r0) * so / sr
            target = float(np.clip(target, 0.72 * D, 1.35 * D)) if so != sr else (r1 - r0) + 0.06
            gap = (r0 - prev_ref_end) if prev_ref_end is not None else 0.0
            prev_ref_end = r1
            pt = call('Create PitchTier', 'p', 0, D)
            for t in np.arange(0.0, D, 0.01):
                tr = r0 + (t / D) * (r1 - r0)
                f = call(rpitch, 'Get value at time', tr, 'Hertz', 'Linear')
                if f == f and f > 0: call(pt, 'Add point', t, f)
            if call(pt, 'Get number of points') > 3: call([pt, man], 'Replace pitch tier')
        else:                                  # words the reference doesn't have: keep the take's own reading
            target, gap = D, 0.0
        dt = call('Create DurationTier', 'd', 0, D); call(dt, 'Add point', D / 2, target / D)
        call([man, dt], 'Replace duration tier')
        res = call(man, 'Get resynthesis (overlap-add)')
        if out: out.append(parselmouth.Sound(np.zeros((1, int(max(0.04, min(gap, 0.7)) * 22050))), 22050))
        out.append(res)
    full = parselmouth.Sound(np.concatenate([s.values for s in out], axis=1), 22050)
    path = f'vo/pt/{i:02d}_guide.wav'; full.save(path, 'WAV'); return path

if __name__ == '__main__':
    import subprocess
    for i, (who, s0, s1) in EXACT.items():
        w = f'vo/pt/{i:02d}_guide.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s0), '-to', str(s1), '-i', REF_ISO, '-ac', '1', '-ar', '22050', w], check=True)
        print(i, revoice(who, w, f'vo/pt/{i:02d}.mp3'))
    for i in PLAN:
        g = guide(i); print(i, g, revoice(PLAN[i][0], g, f'vo/pt/{i:02d}.mp3'))
