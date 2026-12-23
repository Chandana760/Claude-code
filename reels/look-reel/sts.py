"""Lines 9-22 (user: "copy the reference"): the reference's own reading of each line, voices isolated from its music
(ref/ref_iso.mp3), re-voiced in the user's character voice with ElevenLabs speech-to-speech (English model).
Where our words differ from the reference (13 'lead tracker', 18 'Oh, I love this already!') the guide is our own take
shaped to the reference's timing and pitch (prosody.py), so it still carries the reference's modulation.
Line 16 'What did you even use?' is Claude's (user's script) with her reference delivery.
Two tries per line; the one heard right (speech-to-text) with Claude/Maya at their usual pitch is kept. Cached in vo/sts/."""
import json, os, numpy as np, parselmouth
import prosody as P, v7takes as V7
LINES = range(9, 23)
WHO = {9: 'C', 10: 'M', 11: 'M', 12: 'C', 13: 'C', 14: 'M', 15: 'C', 16: 'C', 17: 'C', 18: 'M', 19: 'X', 20: 'C', 21: 'M', 22: 'C'}
WORDS = {9: "I noticed. Fine, I'll go where you actually look.", 10: "Where's that?", 11: "You're on my home screen.",
         12: "I made a widget.", 13: "It's connected to your lead tracker.", 14: "Wait, now it's a chart.",
         15: "You got numbers. Numbers get a chart.", 16: "What did you even use?", 17: "Glance.",
         18: "Oh, I love this already!", 19: "Can I have that widget?", 20: "Shared it. Subscribe.",
         21: "So now I'll look at you more than Instagram.", 22: "That was the plan."}
LEVEL = {'C': 110, 'M': 230, 'X': 110}


def revoice(i, seed):
    out = f'vo/sts/{i:02d}_{seed}.mp3'
    return P.api(out, f'https://api.elevenlabs.io/v1/speech-to-speech/{P.VOICES[WHO[i]]}?output_format=mp3_44100_128',
                 {'model_id': 'eleven_english_sts_v2', 'remove_background_noise': 'true', 'seed': str(seed),
                  'voice_settings': json.dumps({'stability': 0.55, 'similarity_boost': 0.9, 'style': 0.0, 'use_speaker_boost': True})},
                 ('audio', f'vo/pt/{i:02d}_guide.wav'))


def med(p, who):
    lo, hi = (120, 600) if who == 'M' else (60, 300)
    f = parselmouth.Sound(p).convert_to_mono().to_pitch(0.01, lo, hi).selected_array['frequency']; f = f[f > 0]
    return float(np.median(f)) if len(f) else 999


def take(i):
    if i not in WHO: return None
    if i == 19: return 'vo/pt/19.mp3'          # Codex: already the reference reading in his voice
    # the English model misheard these ('Bean Tracker', 'Lance', garbled); the multilingual speech-to-speech takes of the
    # same reference guides are heard right: 'It's connected to your lead tracker.' / 'Glance.' / 'Oh, I love this already.'
    if i in (13, 17, 18): return f'vo/pt/{i:02d}.mp3'
    best = None
    for seed in (71, 72):
        p = revoice(i, seed)
        ok = V7.W(V7.heard(p)) == V7.W(WORDS[i])
        sc = (ok, -abs(np.log(med(p, WHO[i]) / LEVEL[WHO[i]])))
        if best is None or sc > best[0]: best = (sc, p)
    return best[1]


if __name__ == '__main__':
    for i in LINES:
        p = take(i); print(i, WHO[i], p, V7.heard(p), int(med(p, WHO[i])))
