import sys;sys.path.insert(0,'.')
import lm, numpy as np, itertools, unicodedata, collections
ct=''.join(c for c in open('ct.txt').read() if c.isalpha())
C=np.array([ord(c)-65 for c in ct]); n=len(C)
# Spanish unigram freqs
t=open('dl/quijote.txt',encoding='utf-8').read()
t=lm.norm(t)
f=np.array([t.count(chr(65+i)) for i in range(26)],float);f/=f.sum()
logf=np.log(f+1e-6)
for m in [3]:
    blocks=C[:n//m*m].reshape(-1,m)  # (41,3)
    rows=np.array(list(itertools.product(range(26),repeat=m)))  # 17576 x 3
    P=(rows@blocks.T)%26   # 17576 x 41
    sc=logf[P].sum(1)
    order=np.argsort(-sc)[:30]
    print('top row scores', [round(float(sc[i]),1) for i in order[:10]])
    print('expected for Spanish ~', round(float((f*logf).sum()*blocks.shape[0]),1), ' random ~', round(float(logf.mean()*blocks.shape[0]),1))
    cand=rows[order[:30]]
    best=[]
    for perm in itertools.permutations(range(30),3):
        M=cand[list(perm)]
        det=int(round(np.linalg.det(M)))%26
        if det%2==0 or det%13==0: continue
        pt=(M@blocks.T).T.reshape(-1)%26
        best.append((lm.score_arr(pt)/(len(pt)-3),perm))
    best.sort(reverse=True)
    for s,perm in best[:5]: print(round(s,3),perm,[cand[i].tolist() for i in perm])
