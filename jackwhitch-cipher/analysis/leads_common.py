import json, itertools, random, math
from collections import Counter, defaultdict
G=json.load(open('/Users/doranchak/projects/github/misc-crypto-mysteries/jackwhitch-cipher/glyphs.json'))
F=['UL','UR','cu','LL','LR','cl']
FIELDS=[tuple(g['fields']) for g in G]   # 118 occurrences
def MI(rows, A, B):
    n=len(rows)
    pa=Counter(tuple(r[i] for i in A) for r in rows)
    pb=Counter(tuple(r[i] for i in B) for r in rows)
    pab=Counter((tuple(r[i] for i in A),tuple(r[i] for i in B)) for r in rows)
    return sum(c/n*math.log2((c/n)/((pa[a]/n)*(pb[b]/n))) for (a,b),c in pab.items())
def shuffle_base(rows,A,B,trials=300):
    vals=[]
    colsB=[tuple(r[i] for i in B) for r in rows]
    for _ in range(trials):
        random.shuffle(colsB)
        n=len(rows)
        pa=Counter(tuple(r[i] for i in A) for r in rows)
        pb=Counter(colsB)
        pab=Counter((tuple(r[i] for i in A),b) for r,b in zip(rows,colsB))
        vals.append(sum(c/n*math.log2((c/n)/((pa[a]/n)*(pb[b]/n))) for (a,b),c in pab.items()))
    m=sum(vals)/len(vals); sd=(sum((v-m)**2 for v in vals)/len(vals))**.5
    return m,sd
if __name__=='__main__':
    random.seed(1)
    res=[]
    idx=list(range(6))
    for k in range(1,4):
        for A in itertools.combinations(idx,k):
            B=tuple(i for i in idx if i not in A)
            if k==3 and A>B: continue
            mi=MI(FIELDS,A,B); m,sd=shuffle_base(FIELDS,A,B)
            res.append(((mi-m)/sd, mi, m, [F[i] for i in A],[F[i] for i in B]))
    res.sort()
    print('z = (MI - shuffled mean)/sd ; z near 0 => fields look independent')
    for z,mi,m,A,B in res: print(f'z={z:6.1f} MI={mi:5.2f} base={m:5.2f}  {A} | {B}')
