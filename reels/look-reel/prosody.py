"""Give each line the reference video's own delivery, in the user's voices (Maya, Claude, Codex).
EXACT: the line's words are the reference's words -> that stretch of the reference (voices isolated from its music)
       is re-voiced in our character's voice with ElevenLabs speech-to-speech.
PLAN:  the words differ -> our own take is stretched word-group by word-group to the reference's timing and given
       the reference's pitch curve (Praat PSOLA), then re-voiced the same way (same method as the designer reel).
Every API result is cached in vo/pt/ (re-runs spend no credits)."""
import glob, hashlib, json, os, uuid, urllib.request, numpy as np, parselmouth
from parselmouth.praat import call
REF_ISO = 'ref/ref_iso.mp3'
STT_REF = 'ref/ref_stt.json'
VOICES = {'M': 'dzZghL9aPTcCifX82myZ', 'C': 'K6tqiJ0lVwyTVpsyAgQq', 'X': 'r7RYga8dg1UIIL7P5C7G'}
RANGE = {'M': (120, 600), 'C': (60, 300), 'X': (60, 300)}
SAY = {0: "[curious] Claude, how many leads came in yesterday?", 2: "[brisk] How much did we spend on ads?",
       4: "[quickly] How many converted?", 7: "[dryly] You ask me the same four things every morning.",
       13: "[cheerfully] It's connected to your lead tracker.", 18: "[delighted] Oh, I love this already!"}
WHO = {0: 'M', 2: 'M', 4: 'M', 7: 'C', 13: 'C', 18: 'M'}
def base_take(i):
    h = hashlib.sha1(f"{WHO[i]}|{VOICES[WHO[i]]}|{SAY[i]}".encode()).hexdigest()[:10]
    return glob.glob(f"vo/*_{WHO[i]}_{h}.mp3")[0]
# line: [(our words, reference words)] in order; REF_WORDS = word index range in the reference transcript
PLAN = {0: [(1, 1), (2, 2), (3, 1), (1, 1)],            # "leads came in" ~ "signups", "yesterday" ~ "today"
        2: [(2, 1), (3, 2), (2, 1)],                    # "How much / did we spend / on ads" ~ "Did / the client / reply"
        4: [(2, 3), (1, 1)],                            # "How many / converted" ~ "Did the client / reply"
        7: [(1, 1)] * 9,                                # same words but "four" for "three"
        13: [(1, 1)] * 4 + [(2, 2)],                    # "lead tracker" ~ "signups, live"
        18: [(1, 1), (2, 1), (2, 2)]}                   # "Oh / I love / this already" ~ "She / said / ship it"
REF_WORDS = {0: (0, 5), 2: (8, 12), 4: (8, 12), 7: (18, 27), 13: (55, 61), 18: (79, 83)}
# (line 9 kept a second speech-to-speech try, stability 0.35: the first was heard as "And noticed")
EXACT = {1: ('C', 3.28, 4.32), 6: ('M', 6.70, 7.70), 8: ('M', 11.98, 14.50), 9: ('C', 15.44, 18.88),
         10: ('M', 19.40, 20.14), 11: ('M', 22.72, 24.18), 12: ('C', 24.70, 25.44), 14: ('M', 29.12, 31.36),
         15: ('C', 31.84, 34.04), 16: ('M', 34.94, 36.42), 17: ('C', 36.90, 37.50), 19: ('X', 41.52, 42.76),
         20: ('C', 43.30, 44.82), 21: ('M', 45.96, 48.90), 22: ('C', 49.40, 50.28)}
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
    who, base, groups = WHO[i], base_take(i), PLAN[i]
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

def take(i):
    """path of the line's re-voiced take (made once, then cached)"""
    if i in EXACT:
        who, s0, s1 = EXACT[i]
        w = f'vo/pt/{i:02d}_guide.wav'
        if not os.path.exists(w):
            import subprocess
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s0), '-to', str(s1), '-i', REF_ISO, '-ac', '1', '-ar', '22050', w], check=True)
        return revoice(who, w, f'vo/pt/{i:02d}.mp3')
    if i in PLAN:
        g = f'vo/pt/{i:02d}_guide.wav'
        if not os.path.exists(g):
            g = guide(i)
        return revoice(WHO[i], g, f'vo/pt/{i:02d}.mp3')
    return None


if __name__ == '__main__':
    for i in sorted(list(EXACT) + list(PLAN)):
        print(i, take(i))
