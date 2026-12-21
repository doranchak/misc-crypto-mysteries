# Search unit size s and Josephus step k that best restores the word order of each decrypted paragraph.
import numpy as np, re, sys
Q=np.load('work/quad_en.npy')
def sc(t):
    s=re.sub('[^A-Z]','',t.upper()); a=np.array([ord(c)-65 for c in s])
    return Q[a[:-3]*17576+a[1:-2]*676+a[2:-1]*26+a[3:]].sum()
def jos(n,k,start=0):
    circle=list(range(n)); out=[]; i=start
    while circle:
        i=(i+k-1)%len(circle); out.append(circle.pop(i))
    return out
def undo(words, s, k, drop_last=0):
    w = words[:len(words)-drop_last] if drop_last else words
    n=(len(w)+s-1)//s
    sizes=[s]*n
    if len(w)%s: sizes[-1]=len(w)%s
    order=jos(n,k)
    # cipher is concatenation of units in Josephus order; unit sizes known by original index
    pos=0; units={}
    for u in order:
        units[u]=w[pos:pos+sizes[u]]; pos+=sizes[u]
    return ' '.join(' '.join(units[u]) for u in range(n))
for k_ in (2,3,4):
    words=open(f'results/joint_para{k_}.txt').read().split()
    res=[]
    for s in range(1,8):
        for k in range(2,10):
            for d in (0,1,2):
                t=undo(words,s,k,d); res.append((sc(t)/len(t),s,k,d))
    res.sort(reverse=True)
    print('para',k_, [(round(a,3),s,k,d) for a,s,k,d in res[:5]])
