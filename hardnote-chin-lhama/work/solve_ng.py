import sys,math,random,unicodedata,collections
S=sys.argv[1]; lang=sys.argv[2]; rev=sys.argv[3]=='rev'; seed=int(sys.argv[4]); merge=sys.argv[5]=='merge'
tfile=sys.argv[6] if len(sys.argv)>6 else f'{S}/work/t1.txt'
fixed=dict(a.split('=') for a in sys.argv[7].split(',')) if len(sys.argv)>7 and sys.argv[7] else {}
def strip(w): return ''.join(c for c in unicodedata.normalize('NFD',w) if unicodedata.category(c)!='Mn')
freq=collections.Counter()
for line in open(f'{S}/lm/{lang}_50k.txt',encoding='utf-8'):
    w,c=line.split(); w=strip(w.lower())
    if w.isalpha() and w.isascii(): freq[w]+=int(c)**0.5
N=4
ng=collections.Counter(); ctx=collections.Counter()
for w,c in freq.items():
    s='_'*(N-1)+w+'_'
    for i in range(len(s)-N+1): ng[s[i:i+N]]+=c; ctx[s[i:i+N-1]]+=c
lp={}
def L(g):
    v=lp.get(g)
    if v is None: v=math.log((ng[g]+0.05)/(ctx[g[:-1]]+0.05*27)); lp[g]=v
    return v
toks=open(tfile).read().replace('-\n','\n').split()
words=[];cur=[]
for t in toks:
    if t in ('*','.','-'):
        if cur: words.append(cur); cur=[]
    else: cur.append(t)
if cur: words.append(cur)
if merge:
    mp={'J2':'J','Zr':'Z','#':'L','LE':'K','W':'T'}
    words=[[mp.get(g,g) for g in w] for w in words]
if rev: words=[w[::-1] for w in words]
glyphs=sorted({g for w in words for g in w}); gi={g:i for i,g in enumerate(glyphs)}
W=[[gi[g] for g in w] for w in words]
letters='abcdefghijklmnopqrstuvwxyz'
def score(m):
    t=0
    for w in W:
        s='_'*(N-1)+''.join(m[i] for i in w)+'_'
        for i in range(len(s)-N+1): t+=L(s[i:i+N])
    return t
random.seed(seed); best=None
free=[i for i,g in enumerate(glyphs) if g not in fixed]
for restart in range(10):
    m=[fixed.get(g) or random.choice(letters) for g in glyphs]
    cs=score(m); T=5.0
    for it in range(50000):
        i=random.choice(free); old=m[i]; j=None
        if random.random()<0.6: m[i]=random.choice(letters)
        else: j=random.choice(free); m[i],m[j]=m[j],m[i]
        ns=score(m)
        if ns>=cs or random.random()<math.exp((ns-cs)/T): cs=ns
        else:
            if j is None: m[i]=old
            else: m[i],m[j]=m[j],m[i]
        T=max(0.25,T*0.99985)
    if best is None or cs>best[0]: best=(cs,list(m))
cs,m=best
print(lang,'rev' if rev else 'fwd','seed',seed,'score',round(cs,1),'per-char',round(cs/sum(len(w)+1 for w in W),2))
print(' '.join(f'{g}={m[gi[g]]}' for g in glyphs))
print(' '.join(''.join(m[i] for i in w) for w in W))
