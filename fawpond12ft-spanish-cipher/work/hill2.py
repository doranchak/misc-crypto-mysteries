import sys;sys.path.insert(0,'.')
import lm, numpy as np, itertools, math
ct=''.join(c for c in open('ct.txt').read() if c.isalpha())
C=np.array([ord(c)-65 for c in ct]); n=len(C)
t=lm.norm(open('dl/quijote.txt',encoding='utf-8').read())
f=np.array([t.count(chr(65+i)) for i in range(26)],float);f/=f.sum()
logf=np.log(f+1e-6)
def det3(M):
    return int(round(np.linalg.det(M)))
for m,offset in [(3,0)]:
    blocks=C[:n//m*m].reshape(-1,m)
    rows=np.array([r for r in itertools.product(range(26),repeat=m) if math.gcd(math.gcd(*r),26)==1])
    P=(rows@blocks.T)%26
    sc=logf[P].sum(1)
    order=np.argsort(-sc)
    print('top row scores', [round(float(sc[i]),1) for i in order[:15]])
    # null: same thing on shuffled ct
    rng=np.random.default_rng(0)
    for trial in range(3):
        Cs=rng.permutation(C);bs=Cs.reshape(-1,m);Ps=(rows@bs.T)%26;ss=logf[Ps].sum(1)
        print(' null top', [round(float(x),1) for x in np.sort(ss)[::-1][:5]])
    cand=rows[order[:40]]
    best=[]
    for perm in itertools.permutations(range(40),3):
        M=cand[list(perm)]
        d=det3(M)%26
        if d%2==0 or d%13==0: continue
        pt=(M@blocks.T).T.reshape(-1)%26
        best.append((lm.score_arr(pt)/(len(pt)-3),perm))
    best.sort(reverse=True)
    for s,perm in best[:5]: print(round(s,3),[cand[i].tolist() for i in perm])
