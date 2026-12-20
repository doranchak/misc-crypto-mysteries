import collections
from common import LINES
def pairs(l): return [l[i:i+2] for i in range(0,len(l),2)]
seq=[pairs(l) for l in LINES]
flat=[p for l in seq for p in l]
cnt=collections.Counter(flat)
order=[p for p,_ in cnt.most_common()]
lab={p:"ABCDEFGHIJKLMNOPQRSTUVWXYZ"[i] for i,p in enumerate(order)}
for l in seq: print(' '.join(l)); print(' '.join(' '+lab[p] for p in l))
print(''.join(lab[p] for l in seq for p in l))
# contact: what follows/precedes each symbol
for p in order:
    nxt=collections.Counter(); prv=collections.Counter()
    for i,q in enumerate(flat):
        if q==p:
            if i+1<len(flat): nxt[lab[flat[i+1]]]+=1
            if i>0: prv[lab[flat[i-1]]]+=1
    print(lab[p],p,cnt[p],'prev',''.join(sorted(prv.elements())),'next',''.join(sorted(nxt.elements())))
