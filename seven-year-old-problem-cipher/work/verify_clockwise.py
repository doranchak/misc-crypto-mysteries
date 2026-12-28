"""Verify: alphabetical 5x5 square without K; each plaintext pair's coordinates read clockwise."""
import itertools
ct=open('results/ciphertext.txt').read().strip()
G='ABCDEFGHIJLMNOPQRSTUVWXYZ'
pos={c:divmod(i,5) for i,c in enumerate(G)}
def dec_variant(order):
    # order: tuple giving, for (ct1 row, ct1 col, ct2 row, ct2 col), which plaintext digit: 0=R1 1=C1 2=R2 3=C2
    out=[]
    for i in range(0,len(ct)-1,2):
        a=pos[ct[i]]; b=pos[ct[i+1]]; D=[a[0],a[1],b[0],b[1]]; Pd=[None]*4
        for j in range(4): Pd[order[j]]=D[j]
        out.append(G[Pd[0]*5+Pd[1]]+G[Pd[2]*5+Pd[3]])
    return ''.join(out)
best=[]
words=['WHEAT','WINTER','JOURNEY','MICHIGAN','FARMERS','HARVEST','CRACKER']
for order in itertools.permutations(range(4)):
    p=dec_variant(order); hits=sum(w.replace('K','C') in p for w in words)
    best.append((hits,order,p))
best.sort(reverse=True)
for h,o,p in best[:3]: print(h,o,p[:60])
