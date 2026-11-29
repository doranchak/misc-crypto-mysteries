import itertools, json, numpy as np, sys
from canon import load
gl=load('fit_out4.json')
cr = [(0,'T','H'),(1,'E','R'),(2,'E','_'),(3,'A','R')]
F = ['UL','UR','cu','LL','LR','cl']
RAD = {'UL':4,'UR':4,'cu':2,'LL':4,'LR':4,'cl':2}
crib_states = []
for gi,c1,c2 in cr:
    c=gl[gi][1]; crib_states.append([c[f] for f in F])
crib_states=np.array(crib_states)   # 4 x 6
perms3=list(itertools.permutations([1,2,3]))
# digit maps: arms: state0->0, states1..3 -> perm ; stems: identity or flip
armmaps=[np.array([0]+list(p)) for p in perms3]   # index by state
stemmaps=[np.array([0,1]),np.array([1,0])]
# enumerate mappings per field -> digit arrays (nfield options) 
opts={}
for f in F:
    opts[f] = armmaps if RAD[f]==4 else stemmaps
# combos of mappings: 6^4*2^2=5184
combos=list(itertools.product(*[range(len(opts[f])) for f in F]))
# digit matrix for each combo: 4 cribs x 6 fields
D=np.zeros((len(combos),4,6),dtype=np.int64)
for ci,cm in enumerate(combos):
    for fi,f in enumerate(F):
        D[ci,:,fi]=opts[f][cm[fi]][crib_states[:,fi]]
letters=lambda ch,o,sp: sp if ch=='_' else ord(ch)-65+o
hits=[]
for order in itertools.permutations(range(6)):   # order from most significant to least
    # place values
    place=[0]*6; mult=1
    for f in reversed(order):
        place[f]=mult; mult*=[4,4,2,4,4,2][f]
    P = (D*np.array(place)).sum(axis=2)    # combos x 4
    for o in (0,1):
      for sp in (0,26,27,28):
        for b in (27,28,29,30,32):
            tgt=np.array([b*letters(c1,o,sp)+letters(c2,o,sp) for _,c1,c2 in cr])
            if tgt.max()>=1024: continue
            m=np.all(P==tgt[None,:],axis=1)
            if m.any():
                for ci in np.nonzero(m)[0]:
                    hits.append((order,o,sp,b,combos[ci]))
print(len(hits))
for h in hits[:40]: print(h)
json.dump([[list(h[0]),h[1],h[2],h[3],list(h[4])] for h in hits],open('brute2.json','w'))
