# Align columns by mutual IC (straight alphabet), then hill-climb a monoalphabetic substitution on the aligned text.
import collections, random, sys, numpy as np
Q = np.load('work/quad_en.npy')
L = open('results/ciphertext_AZ.txt').read()
paras = [p for p in L.split('\n') if p.strip()]
def freq(col):
    c=collections.Counter(col); n=len(col); return [c.get(chr(65+i),0)/n for i in range(26)]
def align(s,p):
    F=[freq(s[i::p]) for i in range(p)]
    # greedy: align each col to col0, then refine against sum of all others
    sh=[0]*p
    for it in range(5):
        for j in range(p):
            best=None
            for t in range(26):
                v=sum(sum(F[i][(a+sh[i])%26]*F[j][(a+t)%26] for a in range(26)) for i in range(p) if i!=j)
                if best is None or v>best[0]: best=(v,t)
            sh[j]=best[1] if j else 0
    return sh
def score(a):
    idx=a[:-3]*17576+a[1:-2]*676+a[2:-1]*26+a[3:]
    return Q[idx].sum()
def climb(a, iters=20000, restarts=20):
    bestg=None
    for r in range(restarts):
        key=list(range(26)); random.shuffle(key); key=np.array(key)
        cur=score(key[a])
        for it in range(iters):
            i,j=random.sample(range(26),2)
            key[i],key[j]=key[j],key[i]
            sc=score(key[a])
            if sc>=cur: cur=sc
            else: key[i],key[j]=key[j],key[i]
        if bestg is None or cur>bestg[0]: bestg=(cur,key.copy())
    return bestg
random.seed(1)
for k,p in [(2,11),(3,13),(4,16)]:
    par=paras[k]
    s=[c for c in par if c.isalpha()]
    sh=align(s,p)
    al=[(ord(c)-65-sh[i%p])%26 for i,c in enumerate(s)]
    a=np.array(al)
    sc,key=climb(a)
    print('para',k,'p',p,'shifts',sh,'score/char',round(sc/len(a),3))
    print(' mono D->P', ''.join(chr(65+key[i]) for i in range(26)))
    # rebuild with punctuation
    out=[];j=0
    for c in par:
        if c.isalpha(): out.append(chr(65+key[al[j]])); j+=1
        else: out.append(c)
    open(f'results/quag_para{k}.txt','w').write(''.join(out))
