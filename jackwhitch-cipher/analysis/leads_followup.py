"""Follow-up tests of the four leads (reproduces the numbers in index.html section 7)."""
import json, itertools, random, math, re
from collections import Counter, defaultdict
D='/Users/doranchak/projects/github/misc-crypto-mysteries/jackwhitch-cipher/'
G=json.load(open(D+'glyphs.json'))
F=['UL','UR','cu','LL','LR','cl']
ROWS=[tuple(g['fields']) for g in G]
DIST=sorted(set(ROWS))
REP=set(list(range(67,75))+list(range(82,90))+list(range(25,29))+list(range(101,105)))   # 2nd/3rd copies of X and B
out={}
def mean_sd(v): m=sum(v)/len(v); return m,(sum((x-m)**2 for x in v)/len(v))**.5 or 1
# ---------- Lead 1: UL x LL product structure
def rect(rows,fi,gi):
    ctx=defaultdict(set)
    for r in rows: ctx[tuple(r[i] for i in range(6) if i not in (fi,gi))].add((r[fi],r[gi]))
    n=0
    for S in ctx.values():
        A=sorted({a for a,b in S}); B=sorted({b for a,b in S})
        for a1,a2 in itertools.combinations(A,2):
            for b1,b2 in itertools.combinations(B,2):
                n+=all(x in S for x in ((a1,b1),(a1,b2),(a2,b1),(a2,b2)))
    return n
random.seed(5); L1={}
for fi,gi in itertools.combinations(range(6),2):
    real=rect(DIST,fi,gi); vals=[]
    for _ in range(300):
        cf=[r[fi] for r in DIST]; cg=[r[gi] for r in DIST]; random.shuffle(cf); random.shuffle(cg)
        rr=set()
        for r,a,b in zip(DIST,cf,cg):
            r=list(r); r[fi]=a; r[gi]=b; rr.add(tuple(r))
        vals.append(rect(list(rr),fi,gi))
    m,sd=mean_sd(vals); L1[F[fi]+'x'+F[gi]]=(real,round(m,2),round((real-m)/sd,1))
out['lead1_rectangles(real, shuffled mean, z)']={k:v for k,v in L1.items() if v[0] or k=='ULxLL'}
out['lead1_other_pairs_with_rectangles']=sum(1 for k,v in L1.items() if v[0] and k!='ULxLL')
block=[g['n'] for g in G if g['fields'][1]==3 and g['fields'][2]==1 and g['fields'][4]==3 and g['fields'][5]==0 and g['fields'][0]<=2 and g['fields'][3]<=2]
out['lead1_block_glyphs']=block
# letter-assignment search using an English bigram table from Python's own docs
import pydoc_data.topics as T
txt=re.sub(r"\s+"," ",re.sub(r"[^A-Za-z ]+"," "," ".join(T.topics.values())).upper())
big=Counter(txt[i:i+2] for i in range(len(txt)-1)); tot=sum(big.values())
lp=lambda a,b: math.log((big.get(a+b,0)+.5)/tot)
AL=[chr(65+i) for i in range(26)]+[' ']
cells=Counter()
for g in G:
    f=g['fields']
    if g['n'] in block: cells[(f[0],f[3])]+=1
scores=[];best=None
for a1,a2 in itertools.permutations([c for c in AL if c!='E'],2):
    for b0,b1 in itertools.permutations([c for c in AL if c!=' '],2):
        a=('E',a1,a2); b=(b0,b1,' ')
        s=sum(n*lp(a[i],b[j]) for (i,j),n in cells.items()); scores.append(s)
        if best is None or s>best[0]: best=(s,a,b)
m,sd=mean_sd(scores)
out['lead1_best_letter_assignment']={'first(UL0..2)':''.join(best[1]),'second(LL0..2)':''.join(best[2]).replace(' ','_'),'z_among_assignments':round((best[0]-m)/sd,1),'n_assignments':len(scores)}
# ---------- Lead 2: chains / adjacency
def chain_stats(rows):
    r={}
    for fi,f in enumerate(F):
        ctx=defaultdict(set)
        for x in rows: ctx[x[:fi]+x[fi+1:]].add(x[fi])
        r[f]=(sum(len(s)>=3 for s in ctx.values()), sum(any(a+1 in s for a in s) for s in ctx.values() if len(s)>1))
    return r
random.seed(12); real=chain_stats(DIST); base={f:([],[]) for f in F}
for _ in range(500):
    cols=[[r[i] for r in DIST] for i in range(6)]
    for c in cols: random.shuffle(c)
    st=chain_stats(list(set(zip(*cols))))
    for f in F: base[f][0].append(st[f][0]); base[f][1].append(st[f][1])
out['lead2_contexts_with_>=3_values(real, shuffled mean, z)']={f:(real[f][0],round(mean_sd(base[f][0])[0],1),round((real[f][0]-mean_sd(base[f][0])[0])/mean_sd(base[f][0])[1],1)) for f in F}
# ---------- Lead 3: stems
cu=[g['fields'][2] for g in G]
n0=sum(cu[i]==0 for i in range(117)); n00=sum(cu[i]==0 and cu[i+1]==0 for i in range(117)); p0=cu.count(0)/118
pv=sum(math.comb(n0,k)*p0**k*(1-p0)**(n0-k) for k in range(n00+1))
uni=[g['fields'] for g in G if g['n'] not in REP]
t=Counter((a[2],b[2]) for a,b in zip(uni[:-1],uni[1:]))
out['lead3_cu0_followed_by_cu0']={'all':f'{n00} of {n0}','chance_rate':round(p0,2),'binomial_p':round(pv,4),'no_repeats_P(cu1|prev0)':round(t[(0,1)]/(t[(0,0)]+t[(0,1)]),2),'no_repeats_P(cu1|prev1)':round(t[(1,1)]/(t[(1,0)]+t[(1,1)]),2)}
out['lead3_stem_state_counts(cu,cl)']={str(k):v for k,v in Counter((g['fields'][2],g['fields'][5]) for g in G).items()}
def mi(x,y):
    n=len(x); px=Counter(x); py=Counter(y); pxy=Counter(zip(x,y))
    return sum(c/n*math.log2((c/n)/((px[a]/n)*(py[b]/n))) for (a,b),c in pxy.items())
random.seed(41); lag=[]
for fa in range(6):
    for fb in range(6):
        x=[r[fa] for r in uni[:-1]]; y=[r[fb] for r in uni[1:]]; real_=mi(x,y); vals=[]
        for _ in range(300):
            s=uni[:]; random.shuffle(s); vals.append(mi([r[fa] for r in s[:-1]],[r[fb] for r in s[1:]]))
        m,sd=mean_sd(vals); lag.append(((real_-m)/sd,F[fa]+'->'+F[fb]))
lag.sort(reverse=True); out['lead3_lag1_dependence_top(z, fields)']=[(round(z,1),n) for z,n in lag[:4]]
nx=defaultdict(Counter)
for a,b in zip(uni[:-1],uni[1:]): nx[a[2]][b[4]==3]+=1
out['lead3_P(next LR==3 | cu)']={str(k):round(v[True]/(v[True]+v[False]),2) for k,v in nx.items()}
# ---------- Lead 4: blank halves
out['lead4_blank_bottom']=[g['n'] for g in G if g['fields'][3:]==[0,0,0]]
out['lead4_blank_top']=[g['n'] for g in G if g['fields'][:3]==[0,0,0]]
tops=Counter(tuple(g['fields'][:2]) for g in G)
pm=(tops[(1,2)]/118)*(tops[(0,3)]/118)*2
out['lead4_chance_both_lone_tops_match_the_two_E_tops']=round(pm,3)
json.dump(out,open('leads_results.json','w'),indent=1,default=str)
print(json.dumps(out,indent=1,default=str))
