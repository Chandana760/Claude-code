"""Voice the MCP reel with the user's ElevenLabs voices (key injected by the proxy). Every take is made ONCE
and cached in vo/ (re-runs never spend credits again):
  * lines whose words are the reference's own (REF_SPANS in script.py): the reference reading re-voiced as
    Maya / Claude with speech-to-speech, so they keep the reference's exact delivery
  * new lines: eleven_v3 text-to-speech with delivery tags
Each take is checked word for word with speech-to-text (word timings cached too). Lines are levelled, placed with
the reference's tight turns (PAUSE), and every word's time inside its line is written to lines.json so the
board writes each item on its word. Writes dialogue.wav, mix.wav (voices; music added later) and lines.json."""
import hashlib, importlib.util, json, os, re, subprocess, urllib.request, uuid
import numpy as np

VOICES = {'M': 'dzZghL9aPTcCifX82myZ', 'C': 'K6tqiJ0lVwyTVpsyAgQq'}   # the user's voices
SR, FPS = 44100, 24
os.makedirs('vo', exist_ok=True)
sp = importlib.util.spec_from_file_location('ep', 'script.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
CAPTION = lambda t: re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', t)).strip()
HDR = {'xi-api-key': 'proxy-injected'}


def h(*a):
    return hashlib.sha1('|'.join(map(str, a)).encode()).hexdigest()[:12]


def post(url, body, ctype):
    r = urllib.request.Request(url, data=body, headers={**HDR, 'Content-Type': ctype})
    return urllib.request.urlopen(r, timeout=300).read()


def multipart(fields, file_field, file_path):
    b = uuid.uuid4().hex; out = b''
    for k, v in fields.items():
        out += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    out += (f'--{b}\r\nContent-Disposition: form-data; name="{file_field}"; filename="{os.path.basename(file_path)}"\r\n'
            f'Content-Type: application/octet-stream\r\n\r\n').encode() + open(file_path, 'rb').read() + f'\r\n--{b}--\r\n'.encode()
    return out, f'multipart/form-data; boundary={b}'


def tts(who, text, stab, take=0):
    path = f'vo/{who}_{h(who, text, stab, take)}.mp3'
    if not os.path.exists(path):
        body = json.dumps({'text': text, 'model_id': 'eleven_v3', 'voice_settings': {'stability': stab}}).encode()
        open(path, 'wb').write(post(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICES[who]}?output_format=mp3_44100_128',
                                    body, 'application/json'))
        print('  generated', path)
    return path


def sts(who, t0, t1, take=0):
    """the reference's own reading of this line, re-voiced in our voice"""
    path = f'vo/{who}_sts_{h(who, t0, t1, take)}.mp3'
    if not os.path.exists(path):
        seg = f'vo/ref_{t0:.2f}_{t1:.2f}.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t0), '-to', str(t1), '-i', m.REF_AUDIO,
                        '-af', 'afade=t=in:d=0.02,areverse,afade=t=in:d=0.03,areverse', '-ac', '1', '-ar', '44100', seg], check=True)
        body, ct = multipart({'model_id': 'eleven_multilingual_sts_v2', 'remove_background_noise': 'true',
                              'voice_settings': json.dumps({'stability': 0.5, 'similarity_boost': 0.85, 'style': 0.0, 'use_speaker_boost': True})},
                             'audio', seg)
        open(path, 'wb').write(post(f'https://api.elevenlabs.io/v1/speech-to-speech/{VOICES[who]}?output_format=mp3_44100_128', body, ct))
        print('  re-voiced', path)
    return path


def stt(path):
    cache = path + '.stt.json'
    if not os.path.exists(cache):
        body, ct = multipart({'model_id': 'scribe_v1', 'timestamps_granularity': 'word'}, 'file', path)
        open(cache, 'w').write(post('https://api.elevenlabs.io/v1/speech-to-text', body, ct).decode())
    return json.load(open(cache))


words_of = lambda t: re.sub(r"[^a-z0-9' ]", " ", re.sub(r"\[[^\]]*\]", " ", t.lower().replace('usb-c', 'usb c').replace('—', ' '))).split()


def load(path, maxgap):
    """decoded take, trimmed, inner pauses shortened to maxgap; also returns a map original time -> new time"""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).copy()
    nz = np.where(np.abs(a) > 0.015)[0]
    s0 = max(0, nz[0] - 600); a = a[s0: nz[-1] + 3000].copy()
    hop = 441; e = np.array([np.sqrt(np.mean(a[k:k + hop] ** 2)) for k in range(0, len(a), hop)])
    quiet = e < 0.06 * e.max(); out, knots, k, n, pos = [], [(0.0, 0.0)], 0, len(e), 0
    while k < n:
        j = k
        while j < n and quiet[j] == quiet[k]: j += 1
        seg = a[k * hop:j * hop]
        if quiet[k] and (j - k) * hop / SR > maxgap and 0 < k and j < n:
            hh = int(maxgap * SR) // 2; seg = np.concatenate([seg[:hh], seg[-hh:]])
        knots.append(((j * hop) / SR, (pos + len(seg)) / SR)); out.append(seg); pos += len(seg); k = j
    a = np.concatenate(out); a[:200] *= np.linspace(0, 1, 200); a[-1500:] *= np.linspace(1, 0, 1500)
    ko, kn = np.array(knots).T
    return a, (lambda t: float(np.interp(t - s0 / SR, ko, kn)))


lines, mix, prev = [], np.zeros(SR * 200, np.float32), 0.0
for i, row in enumerate(m.SCRIPT):
    who, text, shot, act = row[:4]
    cap = m.CAPTIONS.get(i, CAPTION(text))
    if i in m.REF_SPANS:
        path = sts(who, *m.REF_SPANS[i])
    else:
        path = tts(who, text, m.STABILITY.get(i, 0.5), m.TAKE.get(i, 0))
    st = stt(path)
    heard = st.get('text', '')
    kf = getattr(m, 'KEEP_FROM', {}).get(i)              # take voiced with a lead-in for a natural reply; keep from this word on
    if kf:
        ws = [w for w in st['words'] if w.get('type') == 'word']
        k0 = next(k for k, w in enumerate(ws) if w['text'].lower().startswith(kf))
        heard = ' '.join(w['text'] for w in ws[k0:])
    ok = words_of(heard) == words_of(cap) or (i in getattr(m, 'CUT_IN_WORD', {}) and
                                                words_of(heard)[:-1] == words_of(cap)[:-1])
    print(f'{i:2d} {who} {"OK " if ok else "CHECK"} heard: {heard}')
    a, tmap = load(path, m.MAXGAP.get(i, 0.14))
    if kf:
        c = max(0, int((tmap(ws[k0]['start']) - 0.07) * SR)); a = a[c:].copy(); a[:300] *= np.linspace(0, 1, 300)
        tmap = (lambda f, c: (lambda t: f(t) - c / SR))(tmap, c)
        st = {**st, 'words': [w for w in st['words'] if w.get('type') == 'word' and w['start'] >= ws[k0]['start']]}
    r = getattr(m, 'STRETCH', {}).get(i)               # slower pace, same pitch and modulation (rubberband)
    if r:
        a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                                          '-af', f'rubberband=tempo={r}:pitchq=quality:formant=preserved:transients=smooth',
                                          '-f', 'f32le', '-'], input=a.tobytes(), capture_output=True).stdout, np.float32).copy()
        tmap = (lambda f, r: (lambda t: f(t) / r))(tmap, r)
    g = getattr(m, 'GAPS', {}).get(i)                   # {word index: pause after it (s)}: slower pace with no time-stretch
    if g:
        ws = [w for w in st['words'] if w.get('type') == 'word']
        for k in sorted(g, reverse=True):
            e0, s1 = tmap(ws[k]['end']), tmap(ws[k + 1]['start']); add = g[k] - (s1 - e0)
            if add > 0:
                q = int((e0 + s1) / 2 * SR); a = np.concatenate([a[:q], np.zeros(int(add * SR), np.float32), a[q:]])
                tmap = (lambda f, q, add: (lambda t: f(t) + (add if f(t) * SR >= q else 0)))(tmap, q, add)
    cut = getattr(m, 'CUT_IN_WORD', {}).get(i)          # (word, seconds into it): she cuts him off mid-word
    if cut:
        w0 = next(w for w in st['words'] if w.get('type') == 'word' and w['text'].lower().startswith(cut[0]))
        n = int((tmap(w0['start']) + cut[1]) * SR); a = a[:n].copy(); a[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))
    rms = np.sqrt(np.mean(a[np.abs(a) > 0.02] ** 2)) if (np.abs(a) > 0.02).any() else 1
    a = a * (0.12 / rms) * 10 ** (m.LEVEL.get(i, 0.0) / 20)
    t = prev + m.PAUSE.get(i, 0.30)
    k = int(t * SR); mix[k:k + len(a)] += a
    d = len(a) / SR; prev = t + d
    hop = SR // FPS
    env = np.array([np.sqrt(np.mean(a[j:j + hop] ** 2)) for j in range(0, len(a), hop)])
    env = np.clip(env / (env.max() or 1) * 1.25, 0, 1)
    wl = [{'w': w['text'], 's': round(tmap(w['start']), 3), 'e': round(min(tmap(w['end']), d), 3)}
          for w in st.get('words', []) if w.get('type') == 'word' and tmap(w['start']) < d]
    lines.append({'t': round(t, 3), 'd': round(d, 3), 'who': who, 'text': cap, 'shot': shot, 'act': act,
                  'env': [round(float(x), 3) for x in env], 'words': wl, 'take': path})
TOTAL = round(round((prev + m.TAIL) * FPS) / FPS, 3)
mix = mix[:int(TOTAL * SR)]; mix = mix / max(1e-6, np.abs(mix).max()) * 0.9
for fn in ('dialogue.wav', 'mix.wav'):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', fn], input=mix.tobytes())
json.dump({'duration': TOTAL, 'fps': FPS, 'lines': lines}, open('lines.json', 'w'))
print('total', TOTAL, 's,', int(round(TOTAL * FPS)), 'frames')
