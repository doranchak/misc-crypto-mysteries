import os
import numpy as np, json, sys, time
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data')
Q={l:np.load(f'{W}/quad_{l}.npy').astype(np.float32) for l in ('fr','en')}
ct=sys.argv[2] if len(sys.argv)>2 else 'UGZXEIFXNSDHMURFRGXAIITSOMZMGHFEN'
C=np.array([ord(c)-65 for c in ct]); n=len(C)
TOP=int(sys.argv[1])
vocab={}
for l in ('en','fr'):
    for w,c in json.load(open(f'{W}/words_{l}.json'))[:TOP]:
        if 2<=len(w)<=14 or w in ('A','I','Y'): vocab[w]=1
theme='CHAMBER VINCENT FABRON FRACTURE VALORANT KINGDOM LEGION TOUR DE FORCE HEAD HUNTER RENDEZVOUS TRADEMARK RADIANT RADIANITE PROTOCOL SPIKE MONSIEUR MON AMI CHERIE SCION OMEGA ALPHA EARTH MIRROR DEADEYE CANYON RIOT GAMES MARSHAL OPERATOR SHERIFF GUARDIAN WEAPON WEAPONS DESIGNER FRENCH PARIS FRANCE AGENT AGENTS'.split()
for t in theme: vocab[t]=1
vocab=list(vocab)
bylen={}
for w in vocab: bylen.setdefault(len(w),[]).append(w)
print('vocab',len(vocab),file=sys.stderr)
res=[]
t0=time.time()
for a in sorted(bylen):
    for b in sorted(bylen):
        L=a+b
        if L<4 or L>24: continue
        A=bylen[a]; B=bylen[b]
        KA=np.array([[ord(c)-65 for c in w] for w in A]); KB=np.array([[ord(c)-65 for c in w] for w in B])
        col=np.resize(np.arange(L),n)
        step=max(1,200000//len(B))
        for i0 in range(0,len(KA),step):
            ka=KA[i0:i0+step]
            K=np.concatenate([np.repeat(ka,len(KB),0),np.tile(KB,(len(ka),1))],1)[:,col]
            for var,P in (('vig',(C-K)%26),('beau',(K-C)%26)):
                idx=((P[:,:-3]*26+P[:,1:-2])*26+P[:,2:-1])*26+P[:,3:]
                for l in ('en','fr'):
                    s=Q[l][idx].mean(1)
                    t=np.argmax(s)
                    if s[t]>-5.0:
                        for t in np.where(s>-5.0)[0]:
                            res.append((float(s[t]),l,var,A[i0+t//len(B)]+'+'+B[t%len(B)],''.join(chr(65+x) for x in P[t])))
print('time',time.time()-t0,file=sys.stderr)
res.sort(reverse=True)
seen=set()
for r in res:
    if r[4] in seen: continue
    seen.add(r[4]); print('%.3f %s %s %-24s %s'%r)
    if len(seen)>=50: break
