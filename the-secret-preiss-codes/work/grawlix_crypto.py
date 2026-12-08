# Treat the Glitch grawlix "@#$%¢ &*”?:¼)&*%$#" as a mono-substitution cryptogram.
# Group1 = @#$%¢ (<=2 words), group2 = &*”?:¼)&*%$# (<=MAXW2 words); bijective symbol->letter map.
# Usage: grawlix_crypto.py TOPWORDS {A|B} MAXW2 [--dump]   (A: ” is one symbol, B: two apostrophes)
import math, sys, collections
TOP=int(sys.argv[1]); variant=sys.argv[2]; MAXW2=int(sys.argv[3])
freq={}
for line in open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'words60k.txt')):
    w,c=line.split(); w=w.lower()
    if w.isalpha() and (len(w)>1 or w in ('a','i')): freq[w]=int(c)
words=list(freq)[:TOP]; tot=sum(freq.values())
lp={w:math.log10(freq[w]/tot) for w in words}
def pat(seq):
    d={}; return tuple(d.setdefault(x,len(d)) for x in seq)
bypat=collections.defaultdict(list); idx=collections.defaultdict(set)
for w in words:
    p=pat(w); bypat[p].append(w)
    for i,c in enumerate(w): idx[(p,i,c)].add(w)
g1=list('@#$%¢')
g2=['&','*','”','?',':','¼',')','&','*','%','$','#'] if variant=='A' else ['&','*',"'","'",'?',':','¼',')','&','*','%','$','#']
def cands(seg,m,inv):
    p=pat(seg); known=[(i,m[s]) for i,s in enumerate(seg) if s in m]
    if known:
        sets=[idx.get((p,i,c),set()) for i,c in known]
        base=set.intersection(*sets) if all(sets) else set()
    else: base=bypat.get(p,[])
    for w in base:
        ok=True
        for s,c in zip(seg,w):
            if s not in m and c in inv: ok=False;break
        if ok: yield w
def segs(syms,maxw,m,inv):
    out=[]
    def dfs(pos,m,inv,acc,sc,k):
        if pos==len(syms): out.append((sc,acc,m,inv)); return
        if k==maxw: return
        for L in range(1,len(syms)-pos+1):
            seg=syms[pos:pos+L]
            if k==maxw-1 and pos+L<len(syms): continue
            for w in cands(seg,m,inv):
                m2=dict(m); inv2=dict(inv)
                for s,c in zip(seg,w): m2[s]=c; inv2[c]=s
                dfs(pos+L,m2,inv2,acc+[w],sc+lp[w],k+1)
    dfs(0,m,inv,[],0.0,0); return out
S2=segs(g2,MAXW2,{},{})
print('group2 parses',len(S2),flush=True)
res=[]
for sc2,a2,m,inv in S2:
    for sc1,a1,_,_ in segs(g1,2,m,inv):
        res.append((sc1+sc2,' '.join(a1)+' | '+' '.join(a2)))
res.sort(reverse=True)
print('full parses',len(res))
print('top scores (log10):', [round(x,1) for x,_ in res[:5]])
if '--dump' in sys.argv:   # parses are mostly word salad, so they go to a file, not the terminal
    with open('grawlix_parses_top200.txt','w') as f:
        for x,t in res[:200]: f.write(f'{x:.1f}\t{t}\n')
