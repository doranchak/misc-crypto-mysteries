"""Scan every partition of the 10 digits into k classes; count long repeats in the class sequence.
A Pollux/homophonic-by-digit-class cipher of English leaves long class-level repeats (repeated words)."""
import json, collections, random, sys, itertools, math
import numpy as np
sys.path.insert(0,'.')
from plants import text, MORSE
s=json.load(open('corrected.json'))['digits']; N=len(s)
A=np.array([int(c) for c in s])
B=np.zeros((10,10)); np.add.at(B,(A[:-1],A[1:]),1)
def markov(k, seed):
    r=random.Random(seed); c=collections.defaultdict(collections.Counter)
    for i in range(k,len(s)): c[s[i-k:i]][s[i]]+=1
    out=list(s[:k])
    while len(out)<N:
        d=c[''.join(out[-k:])]; ks=list(d); out.append(r.choices(ks,weights=[d[x] for x in ks])[0])
    return np.array([int(x) for x in out])
def pollux_habit(seed, sets):
    """English Morse; each symbol's digit chosen from its set using Arcturus' own transition habits"""
    r=random.Random(seed)
    ms='x'.join(MORSE[c] if c!=' ' else 'x' for c in text)
    out=[r.choice(sets['x'])]
    for sym in ms:
        if len(out)>=N: break
        cand=sets[sym]; w=[B[out[-1],d]+0.5 for d in cand]
        out.append(r.choices(cand,weights=w)[0])
    return np.array(out[:N])
def partitions(k):
    seen=set()
    for lab in itertools.product(range(k), repeat=10):
        if len(set(lab))<k: continue
        m={}; canon=tuple(m.setdefault(x,len(m)) for x in lab)
        if canon in seen: continue
        seen.add(canon); yield np.array(canon)
MAXSHARE=0.75
def rep_count(cls, k, L):
    # rolling hash of L-grams over base k; ignore near-constant windows (one class > MAXSHARE)
    n=len(cls)-L+1
    h=np.zeros(n, dtype=np.int64)
    for j in range(L): h=h*k+cls[j:n+j]
    cs=np.zeros((k,len(cls)+1),dtype=np.int32)
    for c in range(k): cs[c,1:]=np.cumsum(cls==c)
    share=np.max(cs[:,L:L+n]-cs[:,0:n],axis=0)/L
    h=h[share<=MAXSHARE]
    if len(h)==0: return 0
    u,c=np.unique(h, return_counts=True); return int((c-1).sum())
def scan(seqs, k, L):
    out=[]
    for lab in partitions(k):
        out.append((lab, [rep_count(lab[x], k, L) for x in seqs]))
    return out
if __name__=='__main__':
    k=int(sys.argv[1]); L=int(sys.argv[2])
    sur=[markov(3, 500+i) for i in range(6)]
    plant_sets={'.':[3,6,7], '-':[1,4,9], 'x':[0,2,5,8]}
    plant=pollux_habit(1, plant_sets)
    seqs=[A, plant]+sur
    res=scan(seqs, k, L)
    def score(i):  # log ratio of seq i vs mean of surrogates (leave-one-out for surrogates)
        best=(-9,None)
        for lab,r in res:
            others=[r[j] for j in range(2,len(seqs)) if j!=i]
            v=math.log((r[i]+1)/(np.mean(others)+1))
            if v>best[0]: best=(v,lab,r[i],np.mean(others))
        return best
    names=['Arcturus','Pollux plant w/ keyboard habits']+[f'surrogate{i}' for i in range(6)]
    out={}
    for i,nm in enumerate(names):
        v,lab,ro,rm=score(i); out[nm]={'max_log_ratio':round(v,3),'partition':lab.tolist(),'repeats':ro,'others_mean':round(float(rm),1)}
        print(f'k={k} L={L} {nm:34s} max log-ratio {v:6.2f}  partition {lab.tolist()}  repeats {ro} vs {rm:.1f}', flush=True)
    # also report the plant's true partition
    true=np.array([[c for c,v in plant_sets.items() if d in v][0] for d in range(10)])
    m={}; canon=np.array([m.setdefault(x,len(m)) for x in true])
    for lab,r in res:
        if (lab==canon).all(): print('plant true partition repeats:', r[1], 'surrogate mean', np.mean(r[2:]), ' Arcturus', r[0])
    json.dump(out, open(f'partition_scan_k{k}_L{L}.json','w'))
