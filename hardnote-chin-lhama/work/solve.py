import sys,math,random,unicodedata,collections
S=sys.argv[1]; lang=sys.argv[2]; rev=sys.argv[3]=='rev'; seed=int(sys.argv[4]); merge=len(sys.argv)>5 and sys.argv[5]=='merge'
tfile=sys.argv[6] if len(sys.argv)>6 else f'{S}/work/t1.txt'
def strip(w): return ''.join(c for c in unicodedata.normalize('NFD',w) if unicodedata.category(c)!='Mn')
freq=collections.Counter()
for line in open(f'{S}/lm/{lang}_50k.txt',encoding='utf-8'):
    w,c=line.split(); w=strip(w.lower())
    if w.isalpha() and w.isascii(): freq[w]+=int(c)
tot=sum(freq.values())
logp={w:math.log(c/tot) for w,c in freq.items()}
tri=collections.Counter(); bi=collections.Counter()
for w,c in freq.items():
    s='^'+w+'$'
    for i in range(len(s)-2): tri[s[i:i+3]]+=c; bi[s[i:i+2]]+=c
def lp_tri(w):
    s='^'+w+'$'; t=0
    for i in range(len(s)-2): t+=math.log((tri[s[i:i+3]]+0.1)/(bi[s[i:i+2]]+2.7))
    return t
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
glyphs=sorted({g for w in words for g in w})
gi={g:i for i,g in enumerate(glyphs)}
W=[[gi[g] for g in w] for w in words]
letters='abcdefghijklmnopqrstuvwxyz'
cache={}
def wscore(s):
    v=cache.get(s)
    if v is None:
        v=logp.get(s)
        if v is None: v=lp_tri(s)-8.0
        cache[s]=v
    return v
def score(m): return sum(wscore(''.join(m[i] for i in w)) for w in W)
random.seed(seed); best=None
for restart in range(6):
    m=[random.choice(letters) for g in glyphs]
    cs=score(m); T=8.0
    for it in range(60000):
        i=random.randrange(len(glyphs)); old=m[i]
        if random.random()<0.6:
            m[i]=random.choice(letters); j=None
        else:
            j=random.randrange(len(glyphs)); m[i],m[j]=m[j],m[i]
        ns=score(m)
        if ns>=cs or random.random()<math.exp((ns-cs)/T): cs=ns
        else:
            if j is None: m[i]=old
            else: m[i],m[j]=m[j],m[i]
        T=max(0.3,T*0.99985)
    if best is None or cs>best[0]: best=(cs,list(m))
cs,m=best
print(lang,'rev' if rev else 'fwd','seed',seed,'score',round(cs,1))
print(' '.join(f'{g}={m[gi[g]]}' for g in glyphs))
out=' '.join(''.join(m[i] for i in w) for w in W)
print(out)
