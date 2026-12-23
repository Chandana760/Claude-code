"""v7 takes, matched to the reference by measurement (ref/ref_iso.mp3, Praat pitch):
 - reference Maya is lively: higher pitch (~210-275 Hz) with a wide swing (x1.8-2.8). Ours was flat (x1.3-1.5).
   -> each Maya line made on its own with eleven_v3 'Creative' (stability 0) and a delivery tag; two tries per line,
      keep the one heard right with the widest, reference-like pitch swing.
 - reference Claude is low, calm and steady (~90-135 Hz, swing x1.3-1.7) and pauses inside his longer lines.
   -> multilingual v2, high stability, no style, natural speed, with the reference's pauses as <break> tags.
 - Codex: the reference reading re-voiced in his voice (vo/pt/19.mp3), as in earlier reels.
All takes cached in vo/v7/ (made once)."""
import hashlib, json, os, re, urllib.request, uuid
import numpy as np, parselmouth
VOICES = {'M': 'dzZghL9aPTcCifX82myZ', 'C': 'K6tqiJ0lVwyTVpsyAgQq'}
M_TEXT = {0: "[curious] Claude, how many leads came in yesterday?",
          2: "[quickly] How much did we spend on ads?",
          4: "[quickly] How many converted?",
          6: "[impatient] When's my next call?",
          8: "[sheepish] And every morning... I forget to open you.",
          10: "[curious] Where's that?",
          11: "[playful] You're on my home screen.",
          14: "[surprised] Wait... now it's a chart!",
          16: "[curious] What did you even use?",
          18: "[delighted] Oh, I love this already!",
          21: "[playful] So now I'll look at you more than Instagram."}
C_TEXT = {1: "You had forty-two", 3: "Eight thousand five hundred", 5: "Seven",
          7: "You ask me the same four things... every morning.",
          9: 'I noticed. <break time="0.5s"/> Fine. <break time="0.4s"/> I\'ll go where you actually look.',
          12: "I made a widget.", 13: "It's connected to your lead tracker.",
          15: 'You got numbers. <break time="0.3s"/> Numbers get a chart.',
          17: "Glance.", 20: 'Shared it. <break time="0.45s"/> Subscribe.', 22: "That was the plan."}
C_SET = {'stability': 0.75, 'similarity_boost': 0.85, 'style': 0.0, 'use_speaker_boost': True, 'speed': 0.9}   # a touch slower (user: Claude going fast)
C_RETRY = (7, 9, 12, 20, 22)
X_TAKE = {19: "vo/pt/19.mp3",
          # 'Oh, I love this already!' read like the reference's excited 'She said, Ship it!' (high ~400-590 Hz):
          # of six excited takes, the one closest to it ([squeals excitedly], median 376 Hz, peaks 451 Hz)
          18: "vo/v7/M_d79df7512c.mp3"}


def tts(who, body):
    h = hashlib.sha1(json.dumps([who, body], sort_keys=True).encode()).hexdigest()[:10]
    out = f'vo/v7/{who}_{h}.mp3'
    if not os.path.exists(out):
        r = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICES[who]}?output_format=mp3_44100_128',
                                   data=json.dumps(body).encode(), headers={'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
        open(out, 'wb').write(urllib.request.urlopen(r, timeout=300).read())
    return out


def heard(p):
    j = p + '.words.json'
    if not os.path.exists(j):
        bnd = uuid.uuid4().hex
        body = (f'--{bnd}\r\nContent-Disposition: form-data; name="model_id"\r\n\r\nscribe_v1\r\n--{bnd}\r\n'
                f'Content-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n').encode() + open(p, 'rb').read() + f'\r\n--{bnd}--\r\n'.encode()
        r = urllib.request.Request('https://api.elevenlabs.io/v1/speech-to-text', data=body,
                                   headers={'xi-api-key': 'proxy-injected', 'Content-Type': f'multipart/form-data; boundary={bnd}'})
        open(j, 'wb').write(urllib.request.urlopen(r, timeout=300).read())
    return json.load(open(j))['text']


W = lambda t: re.sub(r"[^a-z' ]", ' ', re.sub(r'\[.*?\]|<.*?>', '', t).lower().replace('home screen', 'home screen')).split()


def swing(p):
    pt = parselmouth.Sound(p).convert_to_mono().to_pitch(0.01, 120, 600).selected_array['frequency']; pt = pt[pt > 0]
    return np.percentile(pt, 90) / np.percentile(pt, 10) if len(pt) > 10 else 0


def cmed(p):
    pt = parselmouth.Sound(p).convert_to_mono().to_pitch(0.01, 60, 300).selected_array['frequency']; pt = pt[pt > 0]
    return float(np.median(pt)) if len(pt) else 999


def take(i):
    if i in X_TAKE:
        return X_TAKE[i]
    if i in C_TEXT:
        body = {'text': C_TEXT[i], 'model_id': 'eleven_multilingual_v2', 'voice_settings': C_SET}
        if i not in C_RETRY:
            return tts('C', body)
        # these first takes drifted up in pitch (~170-200 Hz vs his steady ~110): try seeds, keep the right words
        # with the median pitch closest to the reference Claude's
        best = None
        for seed in (None, 31, 32):
            p = tts('C', body if seed is None else {**body, 'seed': seed})
            ok = W(heard(p)) == W(C_TEXT[i])
            sc = (ok, -abs(cmed(p) - 110))
            if best is None or sc > best[0]:
                best = (sc, p)
        return best[1]
    if i in M_TEXT:
        best = None
        for seed in (21, 22):
            p = tts('M', {'text': M_TEXT[i], 'model_id': 'eleven_v3', 'voice_settings': {'stability': 0.0}, 'seed': seed})
            ok = W(heard(p)) == W(M_TEXT[i])
            sc = (ok, min(swing(p), 2.6))
            if best is None or sc > best[0]:
                best = (sc, p)
        return best[1]
    return None


if __name__ == '__main__':
    for i in range(23):
        p = take(i)
        if p: print(i, p, heard(p), round(swing(p), 2))
