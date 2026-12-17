# Are the initials of each part uniform (like Vigenere ciphertext) or like initials of freely chosen words?
# LLR = log P(initials | word-list initial distribution) - log P(initials | uniform); simulated under both hypotheses.
import sys,json; sys.path.insert(0,'.')
from common import *
from collections import Counter
import numpy as np
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
top=[l.split()[0] for l in open('count_1w_top50k.txt')][:20000]
c=Counter(w[0].upper() for w in top if w[0].isalpha()); t=sum(c.values())
V=np.array([(c[a]+1)/(t+26) for a in A]); U=np.ones(26)/26
parts=load_parts(); P=[''.join(w[0] for w in p).upper() for p in parts]
rng=np.random.default_rng(42); out={}
def ic(x):
    cnt=np.bincount(x,minlength=26); n=len(x); return float((cnt*(cnt-1)).sum()/(n*(n-1)))
for i,ct in enumerate(P):
    x=toidx(ct); n=len(x)
    llr=float(np.log(V[x]).sum()-np.log(U[x]).sum())
    simU=np.array([np.log(V[s]).sum()-np.log(U[s]).sum() for s in rng.integers(0,26,(20000,n))])
    simV=np.array([np.log(V[s]).sum()-np.log(U[s]).sum() for s in rng.choice(26,(20000,n),p=V)])
    icU=np.array([ic(s) for s in rng.integers(0,26,(20000,n))])
    r=dict(n=n,llr=round(llr,2),p_if_uniform=float((simU>=llr).mean()),p_if_words=float((simV<=llr).mean()),
           ic=round(ic(x),4),p_ic_if_uniform=float((icU>=ic(x)).mean()),distinct=len(set(ct)))
    out['part%d'%(i+1)]=r; print('part',i+1,r)
json.dump(out,open('../results/decoy_test.json','w'),indent=1)
