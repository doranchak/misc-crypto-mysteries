import itertools
C='tak yzbm hdqoeifs ovsgf zds gsqm wm ysnqxzbp'
P='how many treasure chest are seen in memeland'
cw,pw=C.split(),P.split()
ks=[]
for a,b in zip(cw,pw):
    assert len(a)==len(b)
    ks.append(''.join(chr((ord(x)-ord(y))%26+65) for x,y in zip(a,b)))
print('keystream per word:',' '.join(ks))
flat=''.join(ks)
print('flat:',flat,len(flat))
from collections import Counter
print(Counter(flat))
# test periodic keys: continuous over letters, continuous over letters+spaces, restart per word
def score(key,mode,off,signed=False):
    n=0;tot=0
    if mode=='letters':
        stream=[key[(i+off)%len(key)] for i in range(len(flat))]
        obs=flat
    elif mode=='spaces':
        stream=[];obs=''
        i=off
        for w,k in zip(pw,ks):
            for ch in k:
                stream.append(key[i%len(key)]);i+=1
            i+=1
        obs=flat
    else:
        stream=[];obs=flat
        for k in ks:
            for j in range(len(k)): stream.append(key[(j+off)%len(key)])
    for s,o in zip(stream,obs):
        if s==o: n+=1
        elif signed and (26-(ord(s)-65))%26==ord(o)-65: n+=1
    return n
res=[]
for L in range(1,7):
    for key in itertools.product('MOZBN',repeat=L):
        key=''.join(key)
        for mode in ['letters','spaces','word']:
            for off in range(L):
                res.append((score(key,mode,off),key,mode,off))
res.sort(reverse=True)
seen=set()
for r in res[:40]:
    print(r)
print('named keys:')
for key in ['ZOOM','MOO','MOON','ZOO','OOM']:
    for mode in ['letters','spaces','word']:
        best=max((score(key,mode,o),o) for o in range(len(key)))
        bests=max((score(key,mode,o,True),o) for o in range(len(key)))
        print(key,mode,'exact',best,'+/-',bests,'of',len(flat))
