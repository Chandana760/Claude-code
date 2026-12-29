"""Round 8 (user: Claude's 'For what?', 'With AI?', 'Good news...' and her 'Write him a reply.' still not good).
Reference re-voiced with more settings where the line is in the reference, plus fresh text takes."""
import json, os, math
import hvoice as H
import hvoice7 as H7
from lines_def import LINES
DIRS = {
  1: ["[curious, short] For what?", "[mildly curious, calm] For what?", "[interested] Hm? For what?", "[neutral, quick] For what?"],
  15: ["[deadpan, after a beat] With AI?", "[dry, slightly incredulous] ...With AI?", "[flat] With AI?", "[quietly, unimpressed] With AI?"],
  17: ["[calm, decisive] Write him a reply.", "[tired, matter-of-fact] Write him a reply.", "[softly, firm] Write him a reply.", "[flat, calm] Write him a reply."],
  18: ["[polite, upbeat, reading the email aloud] Good news. We already use AI. That's why it's six weeks.",
       "[cheerful, professional] Good news! We already use AI. That's why it's six weeks.",
       "[warm, confident] Good news. We already use AI... That's why it's six weeks.",
       "[bright, matter-of-fact] Good news. We already use AI. That's why it's six weeks."],
}
res = {}
for i, texts in DIRS.items():
    who, text, _, r, ex = LINES[i]
    cand = [H.tts(who, {'text': t, 'model_id': 'eleven_v3', 'voice_settings': {'stability': 0.5}, 'seed': sd}) for t in texts for sd in (801,)]
    cand += [H.tts(who, {'text': texts[0], 'model_id': 'eleven_v3', 'voice_settings': {'stability': 1.0}, 'seed': 802})]
    if who == 'C':
        cand += [H.tts('C', {'text': text, 'model_id': 'eleven_multilingual_v2', 'voice_settings': {'stability': st, 'similarity_boost': 0.85, 'style': sty, 'use_speaker_boost': True}, 'seed': 803 + k})
                 for k, (st, sty) in enumerate(((0.45, 0.25), (0.6, 0.1)))]
    if ex:
        cand += [H7.sts2(i, m, st, sd) for m, st, sd in (('eleven_multilingual_sts_v2', 0.3, 811), ('eleven_english_sts_v2', 0.65, 812))]
    rows = []
    for p in cand:
        e = H.evaluate(i, p)
        print(i, p, repr(H.heard(p)), e, flush=True)
        if e: rows.append((round(H7.refmatch(i, e) if r else e[0], 3), p))
    res[i] = sorted(rows, reverse=True)
json.dump(res, open('vo/options8.json', 'w'), indent=1)
