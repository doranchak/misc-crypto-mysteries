# Joint solve: shared plaintext alphabet tau (Quagmire I), per-paragraph periodic shift keys.
# C = (tau[P] + k[i mod p]) mod 26 ; decrypt P = M[(C - k) mod 26] with M = tau^-1
import collections, random, numpy as np
Q = np.load('work/quad_en.npy')
L = open('results/ciphertext_AZ.txt').read()
paras = [p for p in L.split('\n') if p.strip()]
segs = [(2,11),(3,13),(4,16)]
data = {k: np.array([ord(c)-65 for c in paras[k] if c.isalpha()]) for k,_ in segs}
def score(a):
    return Q[a[:-3]*17576+a[1:-2]*676+a[2:-1]*26+a[3:]].sum()
def dec(k,p,keys,M):
    c=data[k]; ks=np.array(keys)[np.arange(len(c))%p]
    return M[(c-ks)%26]
def total(K,M):
    return sum(score(dec(k,p,K[k],M)) for k,p in segs)
random.seed(7)
M = np.array([ord(x)-65 for x in 'KPVEOZQHYWXFNICMJSURLTABDG'])
K = {2:[0, 12, 16, 22, 10, 13, 12, 0, 14, 21, 0], 3:[0, 25, 3, 18, 6, 23, 0, 24, 2, 25, 22, 11, 11], 4:[0, 5, 12, 16, 14, 1, 7, 8, 20, 9, 2, 0, 21, 0, 6, 9]}
# rough per-paragraph offset
for k,p in segs:
    best=max(range(26), key=lambda o: score(dec(k,p,[(x+o)%26 for x in K[k]],M)))
    K[k]=[(x+best)%26 for x in K[k]]
cur=total(K,M)
for rnd in range(6):
    # optimize each key position
    for k,p in segs:
        for i in range(p):
            bestv,bt=None,None
            for t in range(26):
                old=K[k][i]; K[k][i]=t
                v=score(dec(k,p,K[k],M))
                if bestv is None or v>bestv: bestv,bt=v,t
                K[k][i]=old
            K[k][i]=bt
    cur=total(K,M)
    # optimize M by swaps
    improved=True
    while improved:
        improved=False
        for i in range(26):
            for j in range(i+1,26):
                M[i],M[j]=M[j],M[i]
                v=total(K,M)
                if v>cur: cur=v; improved=True
                else: M[i],M[j]=M[j],M[i]
    print(rnd, round(cur,1), ''.join(chr(65+x) for x in M), {k:K[k] for k,_ in segs})
np.save('results/joint_M.npy',M)
import json; json.dump({str(k):K[k] for k,_ in segs}, open('results/joint_keys.json','w'))
for k,p in segs:
    d=dec(k,p,K[k],M); out=[];j=0
    for c in paras[k]:
        if c.isalpha(): out.append(chr(65+d[j])); j+=1
        else: out.append(c)
    open(f'results/joint_para{k}.txt','w').write(''.join(out))
