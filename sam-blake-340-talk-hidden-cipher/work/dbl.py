import sys,re; sys.path.insert(0,'/private/tmp/claude-501/s/845569979731/scratchpad/work')
import numpy as np
from collections import Counter
from score import CT
Q=np.load('/private/tmp/claude-501/s/845569979731/scratchpad/work/quadgrams_en.npy').ravel()
n=286
a=(np.frombuffer(CT.upper().encode(),dtype=np.uint8)-65).astype(np.int64)
def scores(t):
    idx=((t[:,:-3]*26+t[:,1:-2])*26+t[:,2:-1])*26+t[:,3:]
    return Q[idx].mean(axis=1)
# vocabulary
talk=open('/private/tmp/claude-501/s/845569979731/scratchpad/pdf/pages.txt').read().lower()
words=Counter(re.findall('[a-z]{3,}',talk))
sub=open('/private/tmp/claude-501/s/845569979731/scratchpad/work/subs60m.txt',errors='ignore').read(20_000_000).lower()
common=[w for w,_ in Counter(re.findall('[a-z]{3,}',sub)).most_common(1500)]
extra='zodiac oranchak blake samblake david jarl vaneycke eycke melbourne hitt parkerhitt parker perseverance intuition luck careful analysis methods cipher ciphers transposition decimation spartan azdecrypt zkdecrypto zodiackiller sanfrancisco chronicle paradice gaschamber hopeyouare kryptos friedman zkdecrypt university mathematica wolfram unimelb'.split()
vocab=sorted(set(list(words)+common+extra))
vocab=[w for w in vocab if 3<=len(w)<=20]
print('vocab',len(vocab),flush=True)
def order(key):
    return sorted(range(len(key)),key=lambda i:(key[i],i))
def dec_perm(key):
    W=len(key); H=-(-n//W); full=n%W or W
    lens=[H if c<full else H-1 for c in range(W)]
    ordr=order(key)  # column read order: lowest letter first
    start={}; pos=0
    for c in ordr: start[c]=pos; pos+=lens[c]
    return np.array([start[c]+r for r in range(H) for c in range(W) if r<lens[c]])
def enc_perm(key):
    W=len(key); ordr=order(key)
    return np.array([i for c in ordr for i in range(c,n,W)])
perms={}
for w in vocab:
    for kind,f in (('d',dec_perm),('e',enc_perm)):
        p=f(w); perms.setdefault(tuple(p),f'{kind}:{w}')
P=np.array(list(perms.keys())); names=list(perms.values())
print('perms',len(P),flush=True)
s1=np.maximum(scores(a[P]),scores(a[P][:,::-1]))
o=np.argsort(-s1)[:3]; print('single',[(round(float(s1[j]),3),names[j]) for j in o],flush=True)
best=[]
for i in range(len(P)):
    t=a[P[i]]          # first stage applied to CT
    T=t[P]
    s=np.maximum(scores(T),scores(T[:,::-1]))
    j=int(np.argmax(s)); best.append((float(s[j]),names[i],names[j]))
    if i%500==0: print(i,max(best),flush=True)
best.sort(reverse=True)
for b in best[:20]: print(round(b[0],3),b[1],'->',b[2])
