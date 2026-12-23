"""v11 (user: Claude's 'connected to your lead tracker' and her voice still not right).
A speaker-similarity check (resemblyzer) showed some re-voiced lines keep the reference speaker's voice
(e.g. 21 is closer to the reference speaker than to Maya). For each line below, several takes are made:
speech-to-speech of the reference reading with stronger voice settings, and eleven_v3 text takes with delivery tags.
Each take is scored: sounds like OUR character (similarity to the user's voice, weighted most) + follows the reference
line's pitch shape + length close to the reference + words heard right. Best is kept (list written to vo/v11/pick.json)."""
import json, os, sys, numpy as np
sys.path.append('/tmp/claude-0/-home-user-Claude-code/41d8dec4-f9fb-50bd-ac20-09717ba681f0/scratchpad')
import prosody as P, v7takes as V7, v9takes as V9, sts as STS
LINES = {10: (44, 46, ["[curious] Where's that?", "Where's that?"]),
         11: (46, 51, ["[playful] You're on my home screen.", "You're on my home screen."]),
         12: (51, 55, ["[proudly] I made a widget.", "I made a widget."]),
         13: (55, 61, ["[cheerfully] It's connected to your lead tracker.", "It's connected to your lead tracker."]),
         14: (61, 66, ["[surprised] Wait... now it's a chart.", "Wait, now it's a chart."]),
         16: (73, 78, ["[curious] What did you even use?", "What did you even use?"]),
         17: (78, 79, ["[simply] Glance.", "Glance."]),
         18: (79, 83, ["[excited] Oh, I love this already!", "[squeals excitedly] Oh, I love this already!"]),
         21: (91, 100, ["[playfully] So now I'll look at you more than Instagram.", "So now I'll look at you more than Instagram."]),
         22: (100, 104, ["[smug] That was the plan.", "That was the plan."])}
WHO = STS.WHO


def sts_strong(i, seed, model):
    out = f'vo/v11/{i:02d}_sts_{model[-6:]}_{seed}.mp3'
    return P.api(out, f'https://api.elevenlabs.io/v1/speech-to-speech/{P.VOICES[WHO[i]]}?output_format=mp3_44100_128',
                 {'model_id': model, 'remove_background_noise': 'true', 'seed': str(seed),
                  'voice_settings': json.dumps({'stability': 0.8, 'similarity_boost': 1.0, 'style': 0.0, 'use_speaker_boost': True})},
                 ('audio', f'vo/pt/{i:02d}_guide.wav'))


def candidates(i):
    out = []
    if i not in (13, 18):                                   # these guides are reshaped takes, not the reference itself
        for seed in (81, 82):
            out.append(sts_strong(i, seed, 'eleven_english_sts_v2'))
        out.append(sts_strong(i, 81, 'eleven_multilingual_sts_v2'))
    for tx in LINES[i][2]:
        for seed in (81, 82):
            out.append(V7.tts(WHO[i], {'text': tx, 'model_id': 'eleven_v3', 'voice_settings': {'stability': 0.5}, 'seed': seed}))
    return out


def score(i, p, vc):
    words = STS.WORDS[i]
    if V7.W(V7.heard(p).replace('-', ' ')) != V7.W(words): return -99, {}
    who = WHO[i]; a, b = LINES[i][:2]
    lo, hi = (120, 700) if who == 'M' else (60, 300)
    rp = V9.REF.extract_part(V9.REFW[a]['start'], V9.REFW[b - 1]['end'])
    rc, _ = V9.contour(rp, lo, hi); sp = V9.speech(p); cc, _ = V9.contour(sp, lo, hi)
    corr = float(np.corrcoef(rc, cc)[0, 1]) if (rc is not None and cc is not None) else 0
    ident, refspk = vc.score(p, who)
    s = 4.0 * ident - 4.0 * max(0, refspk - ident + 0.03) + 0.6 * corr - 0.8 * abs(np.log(sp.duration / rp.duration))   # must sound like OUR voice, not the reference speaker
    return s, dict(ident=round(ident, 3), refspk=round(refspk, 3), corr=round(corr, 2), dur=round(sp.duration, 2), ref=round(rp.duration, 2))


if __name__ == '__main__':
    import vcheck as vc
    picks = {}
    for i in LINES:
        rows = sorted(((score(i, p, vc), p) for p in candidates(i)), key=lambda r: -r[0][0])
        picks[i] = rows[0][1]
        print(i, STS.WORDS[i])
        for (s, d), p in rows[:3]: print('   ', round(s, 2), d, p)
    json.dump(picks, open('vo/v11/pick.json', 'w'), indent=1)
