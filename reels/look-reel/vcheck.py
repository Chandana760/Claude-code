import sys; sys.path.append('/tmp/claude-0/-home-user-Claude-code/41d8dec4-f9fb-50bd-ac20-09717ba681f0/scratchpad')
sys.path.insert(0, '.')
from vsim import emb
import numpy as np, json, glob
import sts, v9takes, v7takes
A = {w: np.mean([emb(f) for f in sorted(glob.glob(f'../met-reel/vo/*_{w}_*.mp3'))[:8]], 0) for w in 'MC'}
ref='ref/ref_iso.mp3'; W=[x for x in json.load(open('ref/ref_stt.json'))['words'] if x['type']=='word']
seg=lambda a,b: emb(ref, W[a]['start'], W[b]['end'])
R={'M': np.mean([seg(27,34),seg(46,50),seg(91,99)],0), 'C': np.mean([seg(18,26),seg(35,43),seg(66,72)],0)}
cos=lambda a,b: float(a@b/np.linalg.norm(a)/np.linalg.norm(b))
def score(p, w): e=emb(p); return cos(e,A[w]), cos(e,R[w])
if __name__ == '__main__':
    L=json.load(open('lines.json'))['lines']
    for i,l in enumerate(L):
        w=l['who']
        if w=='X': continue
        p = sts.take(i) or v9takes.take(i) or v7takes.take(i)
        a,r=score(p,w); print(i,w,'ours',round(a,3),'refspk',round(r,3),p)
