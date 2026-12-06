"""Reproducible statistics for the report -> data/results.json
python3.11 -I work/analysis.py
"""
import json, math, random, importlib.util, glob
from collections import Counter
from math import comb
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parent
spec=importlib.util.spec_from_file_location('norm',HERE/'norm.py'); norm=importlib.util.module_from_spec(spec); spec.loader.exec_module(norm)
REPO=ROOT.parent
EN=(REPO/'tibia-469-language/work/en_corpus.txt').read_text().upper()
DE=(REPO/'tibia-469-language/work/de_corpus.txt').read_text().upper()
R={}
def stats(seq):
    c=Counter(seq); N=len(seq)
    ic=sum(v*(v-1) for v in c.values())/(N*(N-1)); H=-sum(v/N*math.log2(v/N) for v in c.values())
    return {'n':N,'types':len(c),'ic':round(ic,4),'entropy':round(H,2),'hapax':sum(1 for v in c.values() if v==1),'freq':c.most_common()}
R['modes']={m:stats([x for _,r in norm.tokens(m) for x in r]) for m in ['raw','coarse','split']}
def reps(s,k):
    c=Counter(tuple(s[i:i+k]) for i in range(len(s)-k+1)); return sum(v-1 for v in c.values() if v>1)
def ztest(seq,k,rng,N=200):
    r=reps(seq,k); nl=[]
    for _ in range(N):
        sh=seq[:]; rng.shuffle(sh); nl.append(reps(sh,k))
    m=sum(nl)/N; sd=(sum((x-m)**2 for x in nl)/N)**.5 or 1
    return {'obs':r,'null_mean':round(m,1),'null_sd':round(sd,1),'z':round((r-m)/sd,1)}
rng=random.Random(2026)
R['repeats']={}
for m in ['coarse','split']:
    seq=[x for _,r in norm.tokens(m) for x in r]
    R['repeats'][m]={k:ztest(seq,k,rng) for k in (2,3,4,5)}
# calibration: letter-level plants and word-level plants
FWE={"THE","OF","AND","TO","A","IN","IS","WAS","THAT","FOR","IT","WITH","AS","BY","I","HE","YOU"}
FWD={"DER","DIE","UND","IN","DEN","VON","ZU","DAS","MIT","SICH","DES","AUF","IST","ICH","NICHT"}
def words_of(t): 
    w=["".join(c for c in x if c.isalpha()) for x in t.split()]; return [x for x in w if x]
WE,WD=words_of(EN),words_of(DE)
def prose(words,n,fw):
    while True:
        i=rng.randrange(len(words)-n-10); ws=[];k=i
        while sum(len(w) for w in ws)<n: ws.append(words[k]); k+=1
        if sum(w in fw for w in ws)>=0.2*len(ws): return "".join(ws)[:n]
cal=[]
N=883
for name,words,fw in [('English',WE,FWE),('German',WD,FWD)]:
    for noise in (0,0.15,0.30):
        zs={2:[],3:[],4:[]}
        for t in range(6):
            p=list(prose(words,N,fw)); top=[c for c,_ in Counter(p).most_common(6)]
            seq=[(c+str(rng.randrange(2))) if c in top else c for c in p]; syms=sorted(set(seq))
            seq=[rng.choice(syms) if rng.random()<noise else s for s in seq]
            for k in zs: zs[k].append(ztest(seq,k,rng,100)['z'])
        cal.append({'label':f'{name} letters, {int(noise*100)}% symbol noise','unit':'letter','z':{k:round(sum(v)/len(v),1) for k,v in zs.items()}})
for noise in (0,0.2):
    zs={2:[],3:[],4:[]}
    for t in range(6):
        while True:
            i=rng.randrange(len(WE)-830); ws=WE[i:i+817]
            if sum(w in FWE for w in ws)>=0.22*817: break
        top=[w for w,_ in Counter(ws).most_common(31)]; lab={w:j for j,w in enumerate(top)}
        seq=[lab[w] if w in lab else 31+hash(w)%31 for w in ws]
        seq=[rng.randrange(62) if rng.random()<noise else s for s in seq]
        for k in zs: zs[k].append(ztest(seq,k,rng,100)['z'])
    cal.append({'label':f'English words as 62 merged glyph labels, {int(noise*100)}% noise','unit':'word','z':{k:round(sum(v)/len(v),1) for k,v in zs.items()}})
R['calibration']=cal
# positional tests
rows=norm.tokens('coarse'); allc=Counter(x for _,r in rows for x in r); NT=sum(allc.values()); L=len(rows)
def tail(n,k,p): return sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(k,n+1))
pos={}
for where,idx in (('first',0),('last',-1)):
    c=Counter(r[idx] for _,r in rows); out=[]
    for s,k in c.most_common(6):
        p=allc[s]/NT; out.append({'glyph':s,'count':k,'lines':L,'base_rate':round(p,3),'expected':round(L*p,1),'p':float('%.2g'%tail(L,k,p))})
    pos[where]=out
pos['W_first_lines']=[k for k,r in rows if r[0]=='W']; pos['v_last_lines']=[k for k,r in rows if r[-1]=='v']
R['position']=pos
# page drift: chi-square p1 vs p2 (coarse, classes with n>=10) with permutation p
seq=[(k[:2],x) for k,r in rows for x in r]
def chi(pairs):
    a=Counter(x for p,x in pairs if p=='p1'); b=Counter(x for p,x in pairs if p=='p2'); na,nb=sum(a.values()),sum(b.values()); s=0
    for g in set(a)|set(b):
        t=a[g]+b[g]
        if t<10: continue
        ea=t*na/(na+nb); eb=t*nb/(na+nb); s+=(a[g]-ea)**2/ea+(b[g]-eb)**2/eb
    return s
obs=chi(seq); labs=[p for p,_ in seq]; xs=[x for _,x in seq]; ge=0
for _ in range(500):
    rng.shuffle(labs); ge+=chi(list(zip(labs,xs)))>=obs
R['page_drift']={'chi2':round(obs,1),'perm_p':round((ge+1)/501,3)}
# solver results
sol={}
for f in sorted(glob.glob(str(HERE/'solve_*_*_*.json'))):
    d=json.loads(Path(f).read_text())
    sol[f"{d['lang']}_{d['mode']}"]={'n':d['n'],'nsym':d['nsym'],'plain_ref':[round(x,1) for x in d['plain_ref']],
        'letter':round(d['letter']['score'],1),'reversed':round(d['letter_reversed']['score'],1),
        'controls':[{'score':round(c['score'],1),'acc':round(c['acc'],2)} for c in d['controls']],
        'nulls':[round(c['score'],1) for c in d['nulls']],'key':d['letter']['key'],'best_text':d['letter']['text']}
R['solver']=sol
(ROOT/'data/results.json').write_text(json.dumps(R,indent=1))
print(json.dumps({k:v for k,v in R.items() if k in ('repeats','calibration','position','page_drift')},indent=0)[:3000])
