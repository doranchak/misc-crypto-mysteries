import collections, random
G=[l.split() for l in open('grid.txt')]
rows=[''.join(r) for r in G]
def colic(S,p):
    tot=0;n=0
    for c in range(p):
        col=[x for x in S[c::p] if x!='X']
        N=len(col)
        if N<2: continue
        cnt=collections.Counter(col)
        tot+=sum(v*(v-1) for v in cnt.values()); n+=N*(N-1)
    return tot/n*10
for name,S in (('all',''.join(rows)),('no3',''.join(r for k,r in enumerate(rows) if k!=2)),('no3,4,10',''.join(r for k,r in enumerate(rows) if k not in (2,3,9)))):
    vals=[(p,round(colic(S,p),3)) for p in range(1,41)]
    # baseline via shuffles
    base={}
    for p in range(1,41):
        sims=[]
        L=list(S)
        for _ in range(300):
            random.shuffle(L); sims.append(colic(''.join(L),p))
        sims.sort(); base[p]=sims[285]
    print(name,len(S))
    print('  ',[(p,v,'*' if v>base[p] else '') for p,v in vals if v>base[p]*0.97])
