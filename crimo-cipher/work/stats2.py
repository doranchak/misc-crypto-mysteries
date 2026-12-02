import json, collections, numpy as np, random, math
s = json.load(open('corrected.json'))['digits']; a=[int(c) for c in s]; n=len(a)
B = np.load('bigram_counts.npy'); cnt=np.bincount(a,minlength=10); E=np.outer(cnt,cnt)/n
# directional asymmetry of numeric neighbours
print('direction  up(x->x+1)  down(x+1->x)  z')
for x in range(0,9):
    u,d=B[x,x+1],B[x+1,x]; print(f'{x}<->{x+1}: {u:4d} {d:4d} z={(u-d)/math.sqrt(u+d):+.1f}')
u,d=B[9,0],B[0,9]; print(f'9->0 / 0->9: {u} {d}')
# touch-typing finger model for the number row
finger = {1:('L',1),2:('L',2),3:('L',3),4:('L',4),5:('L',4),6:('R',4),7:('R',4),8:('R',3),9:('R',2),0:('R',1)}
def cls(x,y):
    if x==y: return 'same key'
    (h1,f1),(h2,f2)=finger[x],finger[y]
    if h1==h2:
        if f1==f2: return 'same finger, other key'
        if abs(f1-f2)==1: return 'same hand, inward roll' if f2>f1 else 'same hand, outward roll'
        return 'same hand, skip' + (' inward' if f2>f1 else ' outward')
    return 'other hand, mirror finger' if f1==f2 else 'other hand, other finger'
O=collections.Counter(); X=collections.Counter()
for x in range(10):
    for y in range(10): O[cls(x,y)]+=B[x,y]; X[cls(x,y)]+=E[x,y]
for k in sorted(O, key=lambda k:-O[k]/X[k]):
    z=(O[k]-X[k])/math.sqrt(X[k])
    print(f'{k:28s} obs {O[k]:5d} exp {X[k]:7.1f} O/E {O[k]/X[k]:.2f}  z={z:+.1f}')
# longest repeats
def repeats(seq, L):
    c=collections.Counter(seq[i:i+L] for i in range(len(seq)-L+1)); return sum(v-1 for v in c.values() if v>1)
print('repeat counts by length:', {L: repeats(s,L) for L in range(4,16)})
# find longest repeated substrings
best=[]
for L in range(30,9,-1):
    c=collections.defaultdict(list)
    for i in range(len(s)-L+1): c[s[i:i+L]].append(i)
    r=[(k,v) for k,v in c.items() if len(v)>1]
    if r: best=r; print('longest repeat length',L, r[:10]); break
