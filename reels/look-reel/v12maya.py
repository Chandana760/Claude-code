"""v12: Maya's lines 10-21, picked by ear-proxy against the reference video.
Many takes in her own voice (eleven_v3, delivery tags, several seeds) plus the reference re-voicings already made;
each is scored on: sounds like the user's Maya (speaker similarity, and NOT like the reference speaker),
follows the reference line's pitch movement (contour correlation), and its length vs the reference line.
Best take per line is written to vo/v12/pick.json (made once, cached)."""
import json, os, sys, numpy as np
sys.path.append('/tmp/claude-0/-home-user-Claude-code/41d8dec4-f9fb-50bd-ac20-09717ba681f0/scratchpad')
import v7takes as V7, v9takes as V9, sts as STS
LINES = {10: (44, 46, ["[curious] Where's that?", "[intrigued] Where's that?", "[curious] Hmm? Where's that?"]),
         11: (46, 51, ["[playful] You're on my home screen.", "[surprised, amused] You're on my home screen.", "[teasing] You're on my home screen."]),
         14: (61, 66, ["[surprised] Wait... now it's a chart.", "[amazed] Wait. Now it's a chart.", "[surprised] Wait, now it's a chart!"]),
         16: (73, 78, ["[curious] What did you even use?", "[impressed] What did you even use?", "[amazed] What did you even use?"]),
         18: (79, 83, ["[excited] Oh, I love this already!", "[squeals excitedly] Oh, I love this already!", "[delighted] Oh! I love this already!"]),
         21: (91, 100, ["[playfully] So now I'll look at you more than Instagram.", "[giggles] So now I'll look at you more than Instagram.",
                        "[teasing] So now I'll look at you more than Instagram."])}


def candidates(i):
    out = [V7.tts('M', {'text': tx, 'model_id': 'eleven_v3', 'voice_settings': {'stability': st}, 'seed': sd})
           for tx in LINES[i][2] for st, sd in ((0.5, 91), (0.5, 92), (0.0, 93))]
    for sd in (71, 72):
        p = f'vo/sts/{i:02d}_{sd}.mp3'
        if os.path.exists(p) and i != 16: out.append(p)
    return out


def score(i, p, vc):
    if V7.W(V7.heard(p).replace('-', ' ')) != V7.W(STS.WORDS[i]): return -99, {}
    a, b = LINES[i][:2]
    rp = V9.REF.extract_part(V9.REFW[a]['start'], V9.REFW[b - 1]['end'])
    rc, _ = V9.contour(rp, 120, 700); sp = V9.speech(p); cc, _ = V9.contour(sp, 120, 700)
    corr = float(np.corrcoef(rc, cc)[0, 1]) if (rc is not None and cc is not None) else 0
    ident, refspk = vc.score(p, 'M')
    s = 3.0 * ident - 4.0 * max(0, refspk - ident + 0.03) + 1.0 * corr - 1.0 * abs(np.log(sp.duration / rp.duration))
    return s, dict(ident=round(ident, 3), refspk=round(refspk, 3), corr=round(corr, 2), dur=round(sp.duration, 2), ref=round(rp.duration, 2))


if __name__ == '__main__':
    import vcheck as vc
    os.makedirs('vo/v12', exist_ok=True); picks = {}
    for i in LINES:
        rows = sorted(((score(i, p, vc), p) for p in candidates(i)), key=lambda r: -r[0][0])
        picks[i] = rows[0][1]; print(i, STS.WORDS[i])
        for (s, d), p in rows[:2]: print('   ', round(s, 2), d, p)
    json.dump(picks, open('vo/v12/pick.json', 'w'), indent=1)
