import sys, math, array, random, time
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/four-part-kryptos-inspired-challenge')
src=open('p4solve2.py').read().split("def viterbi(phase):")[0]
exec(src)
seed=int(sys.argv[1]); iters=int(sys.argv[2])
toks=open('p4_tokens_hc3.txt').read().split()
def dec(tokens):
    N=len(tokens); return [u2n((tokval(t)-ALPHA.index(KEY[(N-1-i)%6]))%40) for i,t in enumerate(tokens)]
def total(tokens): return score(untrans(dec(tokens)))
random.seed(seed)
cur=total(toks); best=(cur,toks[:]); t0=time.time()
for it in range(iters):
    temp=max(20.0,3000*(1-it/iters))
    cand=toks[:]
    mv=random.random()
    if mv<0.5:
        i=random.randrange(len(cand)-1); s=cand[i]+cand[i+1]; opts=[]
        for k in (1,2):
            x,y=s[:k],s[k:]
            if 1<=len(y)<=2 and valid(x) and valid(y) and (x,y)!=(cand[i],cand[i+1]): opts.append((x,y))
        if not opts: continue
        x,y=random.choice(opts); cand[i],cand[i+1]=x,y
    else:
        # merge at p, split at q (count preserving)
        p=random.randrange(len(cand)-1); m=cand[p]+cand[p+1]
        if not(len(m)==2 and valid(m)): continue
        q=p+random.randint(-12,12)
        cand[p:p+2]=[m]
        if not(0<=q<len(cand)): continue
        t=cand[q]
        if len(t)!=2: continue
        if not(valid(t[0]) and valid(t[1])): continue
        cand[q:q+1]=[t[0],t[1]]
    if len(cand)!=len(toks): continue
    s=total(cand)
    if s>=cur or random.random()<math.exp((s-cur)/temp):
        toks=cand; cur=s
        if s>best[0]: best=(s,cand[:])
print('seed',seed,'best',int(best[0]),'time',int(time.time()-t0))
print(''.join(ALPHA[x] for x in untrans(dec(best[1]))))
open('p4_sa_%d.txt'%seed,'w').write(' '.join(best[1]))
