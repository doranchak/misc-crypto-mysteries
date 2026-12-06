"""Homophonic SA solver (AZdecrypt-style 5-gram scoring) for the 1910 Stevens County letter.
Runs the transcription (several normalisations) in English and German, plus planted
controls (same length, same symbol count, 10% symbol noise) and shuffled nulls.
Prints scores only; texts go to the JSON file.
Usage: python3.11 -I solve_homophonic.py LANG MODE SEED
"""
import collections, gzip, json, math, random, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import importlib.util
spec=importlib.util.spec_from_file_location('norm',HERE/'norm.py'); norm=importlib.util.module_from_spec(spec); spec.loader.exec_module(norm)
NG=Path.home()/"projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams"
TABLES={'en':NG/"5-grams_english_jarlve_reddit_v1912.gz",'de':NG/"Languages/5-grams_german_jarlve_wortschatz_v1.gz"}
CORP={'en':HERE.parents[1]/"tibia-469-language/work/en_corpus.txt",'de':HERE.parents[1]/"tibia-469-language/work/de_corpus.txt"}
A="ABCDEFGHIJKLMNOPQRSTUVWXYZ"; IDX={c:i for i,c in enumerate(A)}
lang=sys.argv[1]; mode=sys.argv[2]; seed=int(sys.argv[3]) if len(sys.argv)>3 else 1
G5=gzip.open(TABLES[lang]).read(); assert len(G5)==26**5
EW=0.75; HREF=4.17
text=CORP[lang].read_text().upper()
WORDS=["".join(c for c in w if c in IDX) for w in text.split()]
WORDS=[w for w in WORDS if w]
LET="".join(WORDS)
FREQ=collections.Counter(LET); TOT=sum(FREQ.values()); UNI=[FREQ[c]/TOT for c in A]
def g(pt,j): return G5[(((pt[j]*26+pt[j+1])*26+pt[j+2])*26+pt[j+3])*26+pt[j+4]]
def ent(cnt,n): return -sum((k/n)*math.log2(k/n) for k in cnt if k)
def tot(s,cnt,n): return s*(ent(cnt,n)/HREF)**EW
def mean_score(pt):
    n=len(pt); cnt=[0]*26
    for x in pt: cnt[x]+=1
    return tot(sum(g(pt,j) for j in range(n-4)),cnt,n)/(n-4)
def solve(ct,rng,iters=200000,restarts=8,t0=200.0,t1=2.0):
    syms=sorted(set(ct)); sidx={s:i for i,s in enumerate(syms)}; c=[sidx[s] for s in ct]; n=len(c); nq=n-4
    POS=[[i for i,x in enumerate(c) if x==s] for s in range(len(syms))]
    TOUCH=[sorted({j for i in POS[s] for j in range(i-4,i+1) if 0<=j<nq}) for s in range(len(syms))]
    best_all=(-1e18,None)
    for _ in range(restarts):
        key=[rng.choices(range(26),weights=UNI)[0] for _ in syms]
        pt=[key[x] for x in c]; cnt=[0]*26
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
    return mean_score(pt),"".join(A[x] for x in pt),{str(s):A[key[sidx[s]]] for s in syms}
FW={'en':{"THE","OF","AND","TO","A","IN","IS","WAS","THAT","FOR","IT","WITH","AS","BY","I","HE","YOU"},
    'de':{"DER","DIE","UND","IN","DEN","VON","ZU","DAS","MIT","SICH","DES","AUF","FUER","IST","IM","DEM","NICHT","EIN","EINE","ICH"}}[lang]
def prose(rng,n):
    while True:
        i=rng.randrange(len(WORDS)-400); ws=[]; k=i
        while sum(len(w) for w in ws)<n: ws.append(WORDS[k]); k+=1
        if sum(w in FW for w in ws)>=0.2*len(ws): return "".join(ws)[:n]
def planted(rng,n,nsym,freqprofile,noise=0.10):
    p=prose(rng,n)
    order=[ch for ch,_ in FREQ.most_common()]
    alloc={ch:1 for ch in order}
    for _ in range(max(0,nsym-26)):
        b=max(order,key=lambda ch:FREQ[ch]/alloc[ch]); alloc[b]+=1
    table={}; k=0
    for ch in order: table[ch]=list(range(k,k+alloc[ch])); k+=alloc[ch]
    ct=[rng.choice(table[ch]) for ch in p]
    for i in range(n):
        if rng.random()<noise: ct[i]=rng.randrange(k)
    return p,ct
if __name__=='__main__':
    rng=random.Random(seed)
    rows=norm.tokens(mode); seq=[x for _,r in rows for x in r]
    n=len(seq); nsym=len(set(seq))
    out={'lang':lang,'mode':mode,'n':n,'nsym':nsym}
    ref=[mean_score([IDX[c] for c in prose(rng,n)]) for _ in range(3)]
    out['plain_ref']=ref
    sc,pt,key=solve(seq,rng); out['letter']={'score':sc,'text':pt,'key':key}
    sc,pt,_=solve(seq[::-1],rng); out['letter_reversed']={'score':sc,'text':pt}
    out['controls']=[]
    for _ in range(2):
        p,ct=planted(rng,n,nsym,None)
        sc,pt,_=solve(ct,rng); out['controls'].append({'score':sc,'acc':sum(a==b for a,b in zip(p,pt))/n,'text':pt,'true':p})
    out['nulls']=[]
    for _ in range(3):
        sh=seq[:]; rng.shuffle(sh); sc,pt,_=solve(sh,rng); out['nulls'].append({'score':sc,'text':pt})
    (HERE/f'solve_{lang}_{mode}_{seed}.json').write_text(json.dumps(out,indent=1))
    print(f"{lang} {mode} n={n} nsym={nsym} plainref={[round(x,1) for x in ref]}")
    print(f"  letter {out['letter']['score']:.1f}  reversed {out['letter_reversed']['score']:.1f}")
    print('  controls',[(round(c['score'],1),round(c['acc'],2)) for c in out['controls']])
    print('  nulls',[round(c['score'],1) for c in out['nulls']])
