import unicodedata,re,itertools,sys
def strip(w): return ''.join(c for c in unicodedata.normalize('NFD',w) if unicodedata.category(c)!='Mn').upper()
freq={}
for line in open('../dl/ca_50k.txt',encoding='utf-8'):
    w,n=line.split(); w=strip(w)
    if w.isalpha(): freq[w]=freq.get(w,0)+int(n)
words=set(freq)
ct="JH ASZ JLKXNP F?XZG CVJKTAZ ULS W?J?NO KJZ I AOH?LDQ".split()
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def score(toks):
    s=0
    for t in toks:
        if '?' in t:
            pat='^'+t.replace('?','.')+'$'
            if any(re.match(pat,w) for w in words if len(w)==len(t)): s+=1
        elif t in words: s+=1
    return s
res=[]
for k in range(26):
    m={c:A[(A.index(c)+k)%26] for c in A}; m['?']='?'
    res.append((score([''.join(m[c] for c in t) for t in ct]),'caesar%d'%k,' '.join(''.join(m[c] for c in t) for t in ct)))
m={c:A[25-A.index(c)] for c in A}; m['?']='?'
res.append((score([''.join(m[c] for c in t) for t in ct]),'atbash',' '.join(''.join(m[c] for c in t) for t in ct)))
rows=['QWERTYUIOP','ASDFGHJKL','ZXCVBNM']
for d in (-2,-1,1,2):
    m={'?':'?'}
    for r in rows:
        for i,c in enumerate(r): m[c]=r[(i+d)%len(r)]
    out=[''.join(m[c] for c in t) for t in ct]
    res.append((score(out),'kbd%d'%d,' '.join(out)))
# vertical kbd
for name,mp in [('up',None)]:
    pass
res.sort(reverse=True)
for r in res[:8]: print(r)
