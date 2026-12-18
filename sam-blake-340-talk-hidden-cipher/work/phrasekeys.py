import sys,re; sys.path.insert(0,'/private/tmp/claude-501/s/845569979731/scratchpad/work')
import numpy as np
from score import CT
Q=np.load('/private/tmp/claude-501/s/845569979731/scratchpad/work/quadgrams_en.npy').ravel()
def scores(t):
    idx=((t[:,:-3]*26+t[:,1:-2])*26+t[:,2:-1])*26+t[:,3:]
    return Q[idx].mean(axis=1)
src="""The Quest to Solve the Zodiac 340 Cipher Sam Blake The University of Melbourne Success in dealing with unknown ciphers is measured by these 4 things in the order named: perseverance, careful methods of analysis, intuition, luck Capt. Parker Hitt Hitt, Capt. Parker, Manual for the Solution of Military Ciphers, Army Services Schools Press, Fort Levenworth, Kansas, 1916 four"""
words=re.findall('[a-z]+',src.lower())
keys=set()
for i in range(len(words)):
    s=''
    for j in range(i,len(words)):
        s+=words[j]
        if len(s)>80: break
        if len(s)>=3: keys.add(s)
keys|={'perseverance','carefulmethodsofanalysis','intuition','luck','zodiac','hitt','parkerhitt','captparkerhitt','samblake','melbourne','unimelb','davidoranchak','jarlvaneycke','zodiackiller','thezodiac','zodiacthreefourty','fortleavenworth','leavenworth','manual','military','solution'}
print('keys',len(keys))
def order(key): return sorted(range(len(key)),key=lambda i:(key[i],i))
def colperm(key,n,kind):
    W=len(key); H=-(-n//W); full=n%W or W
    lens=[H if c<full else H-1 for c in range(W)]
    if kind=='d':
        start={}; pos=0
        for c in order(key): start[c]=pos; pos+=lens[c]
        return [start[c]+r for r in range(H) for c in range(W) if r<lens[c]]
    if kind=='e':
        return [i for c in order(key) for i in range(c,n,W)]
    # Myszkowski: columns with same letter read together row by row
    groups=sorted(set(key)); seq=[]
    for g in groups:
        cols=[c for c in range(W) if key[c]==g]
        for r in range(H):
            for c in cols:
                if r*W+c<n: seq.append(r*W+c)
    seq=np.array(seq)
    if kind=='m':   # CT was produced by reading seq; PT[seq[k]]=CT[k]
        inv=np.empty(n,int); inv[seq]=np.arange(n); return list(inv)
    return list(seq)  # 'M' other direction
for label,s in (('all',CT),('main260',CT[:260])):
    n=len(s); a=(np.frombuffer(s.upper().encode(),dtype=np.uint8)-65).astype(np.int64)
    perms={}
    for k in keys:
        if len(k)>=n: continue
        for kind in 'deMm':
            perms.setdefault(tuple(colperm(k,n,kind)),kind+':'+k)
    P=np.array(list(perms.keys())); names=list(perms.values())
    T=a[P]; s1=np.maximum(scores(T),scores(T[:,::-1]))
    o=np.argsort(-s1)[:4]; print(label,'single',[(round(float(s1[j]),3),names[j]) for j in o],flush=True)
    best=[]
    for i in range(len(P)):
        T2=a[P[i]][P]; sc=np.maximum(scores(T2),scores(T2[:,::-1])); j=int(np.argmax(sc))
        best.append((float(sc[j]),names[i],names[j]))
    best.sort(reverse=True); print(label,'double',[(round(b[0],3),b[1],b[2]) for b in best[:4]],flush=True)
