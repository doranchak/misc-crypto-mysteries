"""Homophonic solve of Arcturus read as 2-digit symbols (offset 0 and 1), with planted controls.
SA + AZdecrypt 5-gram scoring (same recipe as minecraft-art-cipher/work/homophonic_solver.py)."""
import collections, gzip, json, math, random, sys, re, string
from pathlib import Path
NG = Path.home()/"projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/5-grams_english_jarlve_reddit_v1912.gz"
G5 = gzip.open(NG).read(); assert len(G5)==26**5
A=string.ascii_uppercase; IDX={c:i for i,c in enumerate(A)}; EW=0.75; HREF=4.17
corpus=open('/Users/doranchak/projects/github/misc-crypto-mysteries/tibia-469-language/work/en_corpus.txt').read().upper()
WORDS=corpus.split(); LET=''.join(c for c in corpus if c.isalpha()); FREQ=collections.Counter(LET)
UNI=[FREQ[c]/len(LET) for c in A]
FW={"THE","OF","AND","TO","A","IN","IS","WAS","THAT","FOR","IT","WITH","AS","BY"}
def g(pt,j): return G5[(((pt[j]*26+pt[j+1])*26+pt[j+2])*26+pt[j+3])*26+pt[j+4]]
def ent(cnt,n): return -sum(k/n*math.log2(k/n) for k in cnt if k)
def tot(s5,cnt,n): return s5*(ent(cnt,n)/HREF)**EW
def mean_score(pt):
    n=len(pt); cnt=[0]*26
    for x in pt: cnt[x]+=1
    return tot(sum(g(pt,j) for j in range(n-4)),cnt,n)/(n-4)
def solve(ct, rng, iters=400000, restarts=3, t0=200.0, t1=2.0):
    syms=sorted(set(ct)); sidx={s:i for i,s in enumerate(syms)}; c=[sidx[s] for s in ct]; n=len(c); nq=n-4
    POS=[[i for i,x in enumerate(c) if x==s] for s in range(len(syms))]
    TOUCH=[sorted({j for i in POS[s] for j in range(i-4,i+1) if 0<=j<nq}) for s in range(len(syms))]
    best_all=(-1e18,None)
    for _ in range(restarts):
        key=[rng.choices(range(26),weights=UNI)[0] for _ in syms]; pt=[key[x] for x in c]
        cnt=[0]*26
        for x in pt: cnt[x]+=1
        s5=sum(g(pt,j) for j in range(nq)); cur=tot(s5,cnt,n); best=(cur,key[:])
        for it in range(iters):
            T=t0*(t1/t0)**(it/iters); s=rng.randrange(len(syms)); old=key[s]; new=rng.randrange(26)
            if new==old: continue
            js=TOUCH[s]; before=sum(g(pt,j) for j in js)
            for i in POS[s]: pt[i]=new
            after=sum(g(pt,j) for j in js); k=len(POS[s]); cnt[old]-=k; cnt[new]+=k
            ns=s5-before+after; sc=tot(ns,cnt,n); d=sc-cur
            if d>=0 or rng.random()<math.exp(d/T):
                key[s]=new; s5,cur=ns,sc
                if cur>best[0]: best=(cur,key[:])
            else:
                for i in POS[s]: pt[i]=old
                cnt[old]+=k; cnt[new]-=k
        if best[0]>best_all[0]: best_all=best
    key=best_all[1]; pt=[key[x] for x in c]
    return mean_score(pt), ''.join(A[x] for x in pt)
def prose(rng,n):
    while True:
        i=rng.randrange(len(WORDS)-2000); ws=[]; k=i
        while sum(len(w) for w in ws)<n: ws.append(''.join(c for c in WORDS[k] if c.isalpha())); k+=1
        if sum(w in FW for w in ws)>=0.25*len(ws): return ''.join(ws)[:n]
def planted(rng,n):
    p=prose(rng,n); order=[ch for ch,_ in FREQ.most_common()]; alloc={ch:1 for ch in order}
    for _ in range(100-26):
        b=max(order,key=lambda ch:FREQ[ch]/alloc[ch]); alloc[b]+=1
    codes=list(range(100)); rng.shuffle(codes); table={}; k=0
    for ch in order: table[ch]=codes[k:k+alloc[ch]]; k+=alloc[ch]
    return p,[rng.choice(table[ch]) for ch in p]
if __name__=='__main__':
    which=sys.argv[1]; rng=random.Random(int(sys.argv[2]) if len(sys.argv)>2 else 1)
    digits=json.load(open('corrected.json'))['digits']; M=1500
    if which=='control':
        p,ct=planted(rng,M); sc,pt=solve(ct,rng)
        res={'run':which,'score':sc,'correct':sum(a==b for a,b in zip(p,pt))/M,'text':pt[:300],'true':p[:300]}
    elif which=='shuffled':
        L=list(digits); rng.shuffle(L); d=''.join(L); ct=[d[i:i+2] for i in range(0,2*M,2)]
        sc,pt=solve(ct,rng); res={'run':which,'score':sc,'text':pt[:300]}
    else:
        off,start=map(int,which.split(':')); d=digits[start+off:]
        ct=[d[i:i+2] for i in range(0,2*M,2)]; sc,pt=solve(ct,rng); res={'run':f'Arcturus offset {off} start {start}','score':sc,'text':pt[:300]}
    res['english_ref']=mean_score([IDX[c] for c in prose(random.Random(3),M)])
    print(json.dumps(res)); open(f'homophonic_{which.replace(":","_")}.json','w').write(json.dumps(res,indent=1))
