"""Variants round 4 (audition 8). Same method as splice_transfer.py, different base takes / styles."""
import re
import splice_transfer as st
from prosody_transfer import revoice, words_of
R0 = [('R', 0.36, 1.51), ('T', 3, (1.51, 1.76)), ('T', 4, (1.76, 1.84)), ('T', 5, (1.84, 2.02))]   # "Claude, can you" = reference
R7 = lambda pause: [('R', 29.20, 30.10), ('S', pause), ('T', 2, (30.45, 30.72)), ('T', 3, (30.72, 31.34)), ('R', 31.34, 32.66)]
A8 = [(2.50, 2.70), (2.70, 2.92), (2.92, 3.02), (3.02, 3.12), (3.12, 3.20), (3.20, 3.43), (3.43, 3.80)]          # "That's Hamza's job."
B8 = [(8.40, 8.52), (8.52, 8.60), (8.60, 8.66), (8.66, 8.72), (8.72, 8.78), (8.78, 8.90), (8.90, 9.12)]          # "Give me a minute."
C8 = [(24.84, 24.96), (24.96, 25.06), (25.06, 25.20), (25.20, 25.35), (25.35, 25.45), (25.45, 25.70), (25.70, 26.40)]  # "With Higgsfield MCP."
R9 = [('T', 0, (29.22, 29.44)), ('T', 1, (29.44, 30.06)), ('S', 0.12), ('R', 33.00, 34.00), ('T', 5, (34.00, 34.32)),
      ('R', 34.32, 34.83), ('T', 7, None), ('T', 8, None), ('R', 34.83, 35.40)]                                 # "He says," like her "He replied,"
# "Who" in the reference starts at 31.28 (it is short); "Move" starts at 32.96, after a reading beat of about 0.4 s
R7n = lambda pause: [('R', 29.20, 30.10), ('S', pause), ('T', 2, None), ('T', 3, None), ('R', 31.27, 32.66)]
R9n = lambda pause, sp: [('T', 0, sp[0]), ('T', 1, sp[1]), ('S', pause), ('R', 32.93, 34.00), ('T', 5, (34.00, 34.32)),
                         ('R', 34.32, 34.83), ('T', 7, None), ('T', 8, None), ('R', 34.83, 35.40)]
V = {   # "He replied" = reference; "He's asking who made this" = one natural phrase from the take
    '07j': ('M', 'vo/aud3/M7a.mp3', [('R', 29.20, 30.10), ('S', 0.35), ('T', 2, None), ('T', 3, None), ('T', 4, None), ('T', 5, None), ('T', 6, None)]),
    '07k': ('M', 'vo/aud3/M7c.mp3', [('R', 29.20, 30.10), ('S', 0.35), ('T', 2, None), ('T', 3, None), ('T', 4, None), ('T', 5, None), ('T', 6, None)]),
    '07l': ('M', 'vo/aud3/M7d.mp3', [('R', 29.20, 30.10), ('S', 0.35), ('T', 2, None), ('T', 3, None), ('T', 4, None), ('T', 5, None), ('T', 6, None)]),
}
WANT = {'00': "claude can you design an ad", '07': "he replied he's asking who made this", '08': "tell him it was a team effort",
        '09': "he says move the logo three pixels to the left"}
norm = lambda t: re.sub(r"[^a-z' ]", " ", t.lower().replace('3', 'three')).split()
st.PLAN.update(V)
OUT = {}
for k in V:
    g = st.build(k)
    for r in range(4):                         # speech-to-speech now and then mishears: keep the first take with the exact words
        p = revoice(V[k][0], g, f'vo/sp/{k}.mp3' if r == 0 else f'vo/sp/{k}_r{r}.mp3')
        heard = ' '.join(w['text'] for w in words_of(p))
        if norm(heard) == norm(WANT[k[:2]]): OUT[k] = p; break
        print('  retry', k, heard)
    print(k, OUT.get(k, 'FAILED'))
open('vo/sp/variants4.txt', 'w').write('\n'.join(f'{k} {v}' for k, v in OUT.items()))
