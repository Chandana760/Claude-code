"""Voice takes for the 'one hour' reel, in the user's own voices (voices.json), each made once and cached in vo/.
Lines with the same words as the reference: its own reading (isolated voice) re-voiced into Maya/Claude
(speech-to-speech, the approach the user picked in the look reel) + a tagged eleven_v3 take.
Other lines: tagged eleven_v3 takes (Claude also multilingual v2, his steady low voice).
Every take must be heard right (speech-to-text). Ranked by: sounds like our character (not the reference speaker),
follows the reference line's pitch movement, length vs the reference line, Claude's low level (~105 Hz) where flat."""
import hashlib, json, os, re, subprocess, urllib.request, uuid, sys
import numpy as np, parselmouth
from lines_def import LINES
VOICES = {'M': 'dzZghL9aPTcCifX82myZ', 'C': 'K6tqiJ0lVwyTVpsyAgQq'}
REFW = [w for w in json.load(open('ref/ref_stt.json'))['words'] if w['type'] == 'word']
REF = parselmouth.Sound('ref/ref_iso.mp3').convert_to_mono()
RANGE = {'M': (120, 600), 'C': (60, 320)}
os.makedirs('vo', exist_ok=True)
# delivery for each line (v3 tags), from listening to the reference line
TAGS = {
  0: ["[tired, exasperated] Claude, I said the strategy deck would be ready in an hour.", "[sighs] Claude... I said the strategy deck would be ready in an hour."],
  1: ["[innocently] When?", "When?"],
  2: ["[flatly] Three hours ago.", "[deadpan] Three hours ago."],
  3: ["[quietly] Oh.", "Oh."],
  4: ["[stressed] They want an update. Just make a first version.", "[tired] They want an update. [sighs] Just make a first version."],
  5: ["[mock cheerful] Making great progress! Nearly there!", "[overly upbeat] Making great progress. Nearly there!"],
  6: ["[flatly] It's not nearly there.", "[deadpan] It's not nearly there."],
  7: ["[less sure] Making progress.", "Making... progress."],
  8: ["[skeptical] Are we?", "[raising an eyebrow] Are we?"],
  9: ["[quietly] Making.", "Making."],
  10: ["[frustrated] Just say it's not ready.", "[exasperated] Just say it's not ready."],
  11: ["[sighs] Why do I always say one hour?", "[groaning] Why do I always say one hour?"],
  12: ["[gently] Because you didn't want them to wait.", "[calm] Because you didn't want them to wait."],
  13: ["[flatly] They're waiting anyway.", "[deadpan] They're waiting anyway."],
  14: ["[calm, reassuring] You've been working on it for three hours. They know.", "[gently] You've been working on it for three hours... They know."],
  15: ["[nervous] My lead replied.", "[worried] My lead replied."],
  16: ["[cautiously] Angry?", "Angry?"],
  17: ["[reading, worried] No rush. Take your time.", "[reading aloud] No rush. Take your time."],
  18: ["[cheerful] That's good!", "[relieved] That's good!"],
  19: ["[flatly] That's worse.", "[dread] That's worse."],
  20: ["[helpful] Want me to write an honest update?", "[eager] Want me to write an honest update?"],
  21: ["[tired] Yes.", "[sighs] Yes."],
  22: ["[matter-of-fact] The deck isn't ready yet. I'm still aligning the data with the campaign goals.",
       "[calm, plain] The deck isn't ready yet. I'm still aligning the data with the campaign goals."],
  23: ["[quickly, flat] Maybe not that honest.", "[deadpan] Maybe not that honest."],
}
C_V2 = {'stability': 0.75, 'similarity_boost': 0.85, 'style': 0.0, 'use_speaker_boost': True, 'speed': 0.95}


def _post(url, data, ctype):
    r = urllib.request.Request(url, data=data, headers={'xi-api-key': 'proxy-injected', 'Content-Type': ctype})
    return urllib.request.urlopen(r, timeout=300).read()


def _form(fields, file=None):
    bnd = uuid.uuid4().hex; body = b''
    for k, v in fields.items(): body += f'--{bnd}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    if file:
        name, fp, ct = file
        body += f'--{bnd}\r\nContent-Disposition: form-data; name="{name}"; filename="{os.path.basename(fp)}"\r\nContent-Type: {ct}\r\n\r\n'.encode() + open(fp, 'rb').read() + b'\r\n'
    return body + f'--{bnd}--\r\n'.encode(), f'multipart/form-data; boundary={bnd}'


def tts(who, body):
    h = hashlib.sha1(json.dumps([who, body], sort_keys=True).encode()).hexdigest()[:10]
    out = f'vo/{who}_{h}.mp3'
    if not os.path.exists(out):
        open(out, 'wb').write(_post(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICES[who]}?output_format=mp3_44100_128',
                                    json.dumps(body).encode(), 'application/json'))
    return out


def ref_wav(i):
    a, b = LINES[i][3]; out = f'vo/ref_{i:02d}.wav'
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(REFW[a]['start'] - 0.08), '-to', str(REFW[b - 1]['end'] + 0.12),
                        '-i', 'ref/ref_iso.mp3', '-ac', '1', '-ar', '44100', out], check=True)
    return out


def sts(i, stab, seed):
    who = LINES[i][0]; out = f'vo/sts_{i:02d}_{stab}_{seed}.mp3'
    if not os.path.exists(out):
        body, ct = _form({'model_id': 'eleven_english_sts_v2', 'remove_background_noise': 'false', 'seed': str(seed),
                          'voice_settings': json.dumps({'stability': stab, 'similarity_boost': 0.95, 'style': 0.0, 'use_speaker_boost': True})},
                         ('audio', ref_wav(i), 'audio/wav'))
        open(out, 'wb').write(_post(f'https://api.elevenlabs.io/v1/speech-to-speech/{VOICES[who]}?output_format=mp3_44100_128', body, ct))
    return out


def heard(p):
    j = p + '.words.json'
    if not os.path.exists(j):
        body, ct = _form({'model_id': 'scribe_v1'}, ('file', p, 'audio/mpeg'))
        open(j, 'wb').write(_post('https://api.elevenlabs.io/v1/speech-to-text', body, ct))
    return json.load(open(j))['text']


NUM = {'3': 'three', '1': 'one'}
def W(t):
    t = re.sub(r'\[.*?\]', ' ', t.lower()); t = re.sub(r'\d+', lambda m: NUM.get(m.group(0), m.group(0)), t)
    return re.sub(r"[^a-z' ]", ' ', t.replace('…', ' ')).split()


def speech(p):
    s = parselmouth.Sound(p).convert_to_mono(); w = [x for x in json.load(open(p + '.words.json'))['words'] if x['type'] == 'word']
    return s.extract_part(max(0, w[0]['start'] - 0.02), w[-1]['end'] + 0.02) if w else s


def contour(snd, lo, hi):
    f = snd.to_pitch(0.01, lo, hi).selected_array['frequency']; v = f > 0
    if v.sum() < 6: return None, float(np.median(f[v])) if v.any() else 0.0
    st = 12 * np.log2(f[v] / np.median(f[v]))
    return np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, v.sum()), st), float(np.median(f[v]))


_VC = None
def vc():
    global _VC
    if _VC is None:
        from vsim import emb
        import glob
        A = {w: np.mean([emb(f) for f in sorted(glob.glob(f'../met-reel/vo/*_{w}_*.mp3'))[:8]], 0) for w in 'MC'}
        seg = lambda i: emb('ref/ref_iso.mp3', REFW[LINES[i][3][0]]['start'], REFW[LINES[i][3][1] - 1]['end'])
        R = {'M': np.mean([seg(0), seg(4), seg(11)], 0), 'C': np.mean([seg(5), seg(12), seg(14)], 0)}
        cos = lambda a, b: float(a @ b / np.linalg.norm(a) / np.linalg.norm(b))
        _VC = lambda p, w: (cos(emb(p), A[w]), cos(emb(p), R[w]))
    return _VC


def evaluate(i, p):
    who, text, _, r, _ = LINES[i]
    if W(heard(p)) != W(text): return None
    sp = speech(p); lo, hi = RANGE[who]; cc, med = contour(sp, lo, hi)
    ident, refspk = vc()(p, who)
    d = dict(ident=round(ident, 3), refspk=round(refspk, 3), med=round(med), dur=round(sp.duration, 2))
    s = 3.0 * ident - 3.0 * max(0.0, refspk - ident + 0.03)
    if r:
        rp = REF.extract_part(REFW[r[0]]['start'], REFW[r[1] - 1]['end']); rc, rmed = contour(rp, lo, hi)
        corr = float(np.corrcoef(rc, cc)[0, 1]) if (rc is not None and cc is not None) else 0.0
        s += 1.0 * corr - 1.0 * abs(np.log(sp.duration / rp.duration))
        d.update(corr=round(corr, 2), ref=round(rp.duration, 2))
    if who == 'C' and i not in (5, 18): s -= 0.8 * abs(np.log(max(med, 1) / 105))   # his steady low voice
    return round(s, 3), d


def candidates(i):
    who, text, _, r, exact = LINES[i]
    out = [tts(who, {'text': t, 'model_id': 'eleven_v3', 'voice_settings': {'stability': 0.5}, 'seed': sd})
           for t in TAGS[i] for sd in (201, 202)]
    if who == 'C' and i not in (5, 18):
        out.append(tts('C', {'text': text, 'model_id': 'eleven_multilingual_v2', 'voice_settings': C_V2, 'seed': 203}))
    if exact:
        out += [sts(i, st, sd) for st, sd in ((0.3, 211), (0.5, 212))]
    return out


if __name__ == '__main__':
    only = [int(x) for x in sys.argv[1:]] or range(len(LINES))
    pick = json.load(open('vo/pick.json')) if os.path.exists('vo/pick.json') else {}
    for i in only:
        rows = sorted([(e, p) for p in candidates(i) for e in [evaluate(i, p)] if e], key=lambda r: -r[0][0])
        print(i, LINES[i][0], LINES[i][1], f'{len(rows)} usable')
        for (s, d), p in rows[:3]: print('    ', s, d, p)
        if rows: pick[str(i)] = rows[0][1]
        json.dump(pick, open('vo/pick.json', 'w'), indent=1)
