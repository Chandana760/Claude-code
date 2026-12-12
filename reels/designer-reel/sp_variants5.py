"""Line 1 redo (user not happy with "an ad"): keep the reference's "Claude, can you", let "design an ad?" breathe at the take's natural pace."""
import re
import splice_transfer as st
from prosody_transfer import revoice, words_of
R = ('R', 0.36, 1.51)
V = {'00n_a': ('M', 'vo/aud2/00_0.mp3', [R, ('T', 3, (1.51, 1.80)), ('T', 4, None), ('T', 5, None)]),
     '00n_b': ('M', 'vo/aud2/00_3.mp3', [R, ('T', 3, (1.51, 1.80)), ('T', 4, None), ('T', 5, None)]),
     '00n_c': ('M', 'vo/aud2/00_0.mp3', [R, ('T', 3, None), ('T', 4, None), ('T', 5, None)])}
norm = lambda t: re.sub(r"[^a-z' ]", " ", t.lower()).split()
st.PLAN.update(V)
for k in V:
    g = st.build(k)
    for r in range(3):
        p = revoice(V[k][0], g, f'vo/sp/{k}.mp3' if r == 0 else f'vo/sp/{k}_r{r}.mp3')
        heard = ' '.join(w['text'] for w in words_of(p))
        if norm(heard) == norm('claude can you design an ad'): print(k, p, [(w['text'], round(w['start'], 2), round(w['end'], 2)) for w in words_of(p)]); break
        print('  retry', k, heard)
