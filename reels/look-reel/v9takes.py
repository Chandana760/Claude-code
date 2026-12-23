"""v9: pick every Claude line (and Maya's 'Oh, I love this already!') by how close it sounds to the reference line.
For each line several takes are made in the user's own voice (eleven_v3 with short delivery tags, and multilingual v2),
then each is scored against the matching reference line (ref/ref_iso.mp3, words timed by speech-to-text):
  - pitch contour shape (semitones, time-normalised, correlation),
  - length (log ratio), and for Claude his reference pitch level (~110 Hz),
  - and the words must be heard right. The best-scoring take is used. All takes cached in vo/v9/ (made once)."""
import hashlib, json, os, numpy as np, parselmouth
import v7takes as V7
VOICES = V7.VOICES
REFW = [w for w in json.load(open('ref/ref_stt.json'))['words'] if w['type'] == 'word']
REF = parselmouth.Sound('ref/ref_iso.mp3').convert_to_mono()
# line: (who, our words, reference word range, [texts to try])
PLAN = {
    1: ('C', "You had forty-two", (5, 8), ["You had forty-two", "[matter-of-fact] You had forty-two"]),
    3: ('C', "Eight thousand five hundred", (5, 8), ["Eight thousand five hundred", "[matter-of-fact] Eight thousand five hundred"]),
    5: ('C', "Seven", (12, 14), ["Seven", "[matter-of-fact] Seven"]),
    7: ('C', "You ask me the same four things every morning.", (18, 27),
        ["[dryly] You ask me the same four things every morning.", "You ask me the same four things... every morning."]),
    9: ('C', "I noticed. Fine. I'll go where you actually look.", (35, 44),
        ["[dryly] I noticed. [sighs] Fine. I'll go where you actually look.", "I noticed... Fine. I'll go where you actually look.",
         "[calm, low voice] I noticed. Fine... I'll go where you actually look.", "[deadpan] I noticed. Fine. I'll go where you actually look."]),
    12: ('C', "I made a widget.", (51, 55), ["[proudly] I made a widget.", "I made a widget."]),
    13: ('C', "It's connected to your lead tracker.", (55, 61), ["[cheerfully] It's connected to your lead tracker.", "It's connected to your lead tracker."]),
    15: ('C', "You got numbers. Numbers get a chart.", (66, 73),
         ["[matter-of-fact] You got numbers. Numbers get a chart.", "You got numbers... Numbers get a chart."]),
    17: ('C', "Glance.", (78, 79), ["[simply] Glance.", "Glance."]),
    20: ('C', "Shared it. Subscribe.", (88, 91), ["[casually] Shared it. Subscribe.", "Shared it... Subscribe."]),
    22: ('C', "That was the plan.", (100, 104), ["[smug] That was the plan.", "That was the plan."]),
    18: ('M', "Oh, I love this already!", (79, 83),
         ["[excited] Oh, I love this already!", "[squeals excitedly] Oh, I love this already!", "[laughs] Oh! I love this already!",
          "[excited] Oh! I LOVE this already!", "[thrilled] Ohh! I love this already!", "[giggles] Oh, I LOVE this already!"]),
}
RANGE = {'C': (60, 300), 'M': (120, 700)}
C2 = {'stability': 0.6, 'similarity_boost': 0.85, 'style': 0.25, 'use_speaker_boost': True, 'speed': 0.95}


def contour(snd, lo, hi):
    p = snd.to_pitch(0.01, lo, hi); f = p.selected_array['frequency']; v = f > 0
    if v.sum() < 8: return None, 0
    st = 12 * np.log2(f[v] / np.median(f[v]))
    x = np.linspace(0, 1, v.sum())
    return np.interp(np.linspace(0, 1, 40), x, st), float(np.median(f[v]))


def ref_part(i):
    a, b = PLAN[i][2]; return REF.extract_part(REFW[a]['start'], REFW[b - 1]['end'])


def speech(p):
    s = parselmouth.Sound(p).convert_to_mono(); w = [x for x in json.load(open(p + '.words.json'))['words'] if x['type'] == 'word']
    return s.extract_part(w[0]['start'], w[-1]['end']) if w else s


def candidates(i):
    who, words, _, texts = PLAN[i]
    out = []
    for tx in texts:
        for seed in (51, 52):
            out.append(V7.tts(who, {'text': tx, 'model_id': 'eleven_v3', 'voice_settings': {'stability': 0.5}, 'seed': seed}))
    if who == 'C':
        out.append(V7.tts('C', {'text': words, 'model_id': 'eleven_multilingual_v2', 'voice_settings': C2, 'seed': 51}))
    return out


def score(i, p):
    who, words, _, _ = PLAN[i]
    norm = lambda t: V7.W(t.replace('42', 'forty two').replace('-', ' '))
    if norm(V7.heard(p)) != norm(words): return -99, {}
    lo, hi = RANGE[who]
    rc, rmed = contour(ref_part(i), lo, hi); sp = speech(p); cc, cmed = contour(sp, lo, hi)
    if cc is None or rc is None: return -50, {}
    corr = float(np.corrcoef(rc, cc)[0, 1])
    rd = ref_part(i).duration; dur = sp.duration
    if i in (1, 3, 5): dur, rd = 1, 1          # clipped later: length doesn't matter
    if i == 3: corr = 0                       # no reference line with these words
    pen_len = abs(np.log(dur / rd))
    pen_lvl = abs(np.log(cmed / 110)) if who == 'C' else abs(np.log(cmed / rmed))
    s = corr - 1.2 * pen_len - 1.5 * pen_lvl
    return s, dict(corr=round(corr, 2), dur=round(sp.duration, 2), ref=round(ref_part(i).duration, 2), f0=int(cmed), refF0=int(rmed))


# cut-off answers: unhurried takes, chosen by length against the reference ('You had 42-' 0.96 s, 'Not y-' ~0.4 s)
FIXED = {1: 'vo/v7/C_21f019fa07.mp3',      # multilingual v2, best contour match (0.56); clipped just before the end of 'two'
         3: 'vo/v7/C_73273415aa.mp3',      # clipped in 'hund-'
         5: 'vo/v7/C_b331e064f6.mp3'}      # eleven_v3 'Sev-' said whole and unhurried (0.48 s), no clipping
_BEST = dict(FIXED)
def take(i):
    if i not in PLAN: return None
    if i not in _BEST:
        _BEST[i] = max(candidates(i), key=lambda p: score(i, p)[0])
    return _BEST[i]


if __name__ == '__main__':
    for i in PLAN:
        rows = sorted(((score(i, p), p) for p in candidates(i)), key=lambda r: -r[0][0])
        print(i, PLAN[i][1])
        for (s, d), p in rows[:3]: print('   ', round(s, 2), d, p, V7.heard(p))
