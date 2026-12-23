"""v14: new Maya options for 'home screen', 'I love this already', 'more than Instagram',
written to the reference's word-by-word shape (stress words in CAPS, punctuation for the pauses).
Ranked by: follows the reference pitch movement, sounds like Maya, length vs reference, and for line 18 how high/excited it is."""
import sys, json, numpy as np
sys.path.append('/tmp/claude-0/-home-user-Claude-code/41d8dec4-f9fb-50bd-ac20-09717ba681f0/scratchpad')
import vcheck as vc, v7takes as V7, v9takes as V9, sts as STS
REFR = {11: (46, 51), 18: (79, 83), 21: (91, 100)}
V3 = {11: ["[surprised, delighted] You're ON my HOME screen!", "[gasps] You're on my HOME screen?!", "[laughs, surprised] You're ON my home screen!",
           "[amused] Wait, you're ON my HOME screen."[6:], "[surprised giggle] You're on my HOME screen!"],
      18: ["[squeals] Oh, I LOVE this already!", "[very excited, high-pitched] Oh! I LOVE this already!", "[excited squeal] Ohh, I love this ALREADY!",
           "[thrilled] Ooh, I LOVE this already!", "[giddy] Oh, I LOVE this already!"],
      21: ["[teasing] So nowww... I'll look at YOU more than Instagram!", "[playful, smiling] So now... I'LL look at you more than INSTAGRAM.",
           "[flirty, playful] Sooo now, I'll look at you more than Instagram.", "[giggles] So now... I'll look at you MORE than Instagram!",
           "[playfully] So now I'll look at you more than... Instagram!"]}
V2 = {11: "You're on my home screen!", 18: "Oh! I love this already!", 21: "So now... I'll look at you more than Instagram!"}
OLD = set(json.load(open('preview/voice_options_key.json')).values())


def ev(i, p):
    a, b = REFR[i]; rp = V9.REF.extract_part(V9.REFW[a]['start'], V9.REFW[b - 1]['end'])
    rc, _ = V9.contour(rp, 120, 700); sp = V9.speech(p); cc, _ = V9.contour(sp, 120, 700)
    corr = float(np.corrcoef(rc, cc)[0, 1]) if cc is not None else 0
    f = sp.to_pitch(pitch_floor=120, pitch_ceiling=700).selected_array['frequency']; med = float(np.median(f[f > 0])) if (f > 0).any() else 0
    idn, rs = vc.score(p, 'M')
    s = corr + 2.5 * idn - 2 * max(0, rs - idn + 0.03) - abs(np.log(sp.duration / rp.duration)) + (min(med / 400, 1.1) if i == 18 else 0)
    return round(s, 2), dict(corr=round(corr, 2), ident=round(idn, 3), refspk=round(rs, 3), med=round(med), dur=round(sp.duration, 2), ref=round(rp.duration, 2))


if __name__ == '__main__':
    out = {}
    for i in V3:
        c = [V7.tts('M', {'text': t, 'model_id': 'eleven_v3', 'voice_settings': {'stability': st}, 'seed': sd})
             for t in V3[i] for st, sd in ((0.0, 141), (0.5, 142))]
        c += [V7.tts('M', {'text': V2[i], 'model_id': 'eleven_multilingual_v2', 'seed': sd,
                           'voice_settings': {'stability': 0.3, 'similarity_boost': 0.85, 'style': 0.7, 'use_speaker_boost': True}}) for sd in (143, 144)]
        rows = sorted(((ev(i, p), p) for p in set(c) - OLD if V7.W(V7.heard(p)) == V7.W(STS.WORDS[i])), key=lambda r: -r[0][0])
        print(i, STS.WORDS[i], len(rows))
        for (s, d), p in rows[:6]: print('  ', s, d, p)
        out[i] = [p for _, p in rows[:4]]
    json.dump(out, open('vo/v14_opts.json', 'w'), indent=1)
