"""Blind simulated-annealing solve of the lower-case words (code words in capitals left out).
usage: python3.11 -I solve_blind.py <corpus_dir> [seeds]"""
import sys, os, re, random, math, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from lm import build, ALPH
from words import W
L=build(sys.argv[1]); K=len(ALPH)
words=[w[1] for w in W if w[5]=='s']
text=' '.join(words).lower()
syms=sorted(set(text)-{' '}); sid={c:i for i,c in enumerate(syms)}
seq=np.array([-1]+[(-1 if c==' ' else sid[c]) for c in text]+[-1]); sp=seq<0
def score(key):
    p=np.where(sp,0,key[np.maximum(seq,0)]); return float(L[p[:-3],p[1:-2],p[2:-1],p[3:]].sum())
def anneal(rng,iters=60000):
    letters=list(range(1,K)); perm=letters[:]; rng.shuffle(perm); key=np.array(perm[:len(syms)])
    s=score(key); best=(s,key.copy()); n=int((~sp).sum()); T0=0.012*n
    for it in range(iters):
        T=T0*(1-it/iters)+0.01; k2=key.copy(); i=rng.randrange(len(syms)); new=rng.choice(letters)
        j=np.where(k2==new)[0]
        if len(j): k2[j[0]]=k2[i]
        k2[i]=new; s2=score(k2)
        if s2>s or rng.random()<math.exp((s2-s)/T):
            key,s=k2,s2
            if s>best[0]: best=(s,key.copy())
    return best
seeds=int(sys.argv[2]) if len(sys.argv)>2 else 12
res=[]
for sd in range(seeds):
    s,k=anneal(random.Random(sd)); res.append((s,k))
    print(f'seed {sd:2d} score {s:8.1f}',file=sys.stderr)
res.sort(key=lambda x:-x[0]); s,k=res[0]
n=int((~sp).sum())
print(f'{len(words)} words, {n} letters, {len(syms)} cipher symbols; best of {seeds} restarts: {s:.1f} ({s/n:.3f}/char)')
print('best key (cipher=plain): '+' '.join(f'{c}={ALPH[k[i]]}' for i,c in enumerate(syms)))
print('restarts reaching best score: %d/%d'%(sum(1 for r in res if abs(r[0]-s)<0.5),seeds))
print('decryption:')
print(''.join(' ' if x<0 else ALPH[k[x]] for x in seq).strip())
