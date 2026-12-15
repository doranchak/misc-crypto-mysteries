import collections
def cyc_score(c, M):
    """sum over s of (alternation of s,s+1 occurrences) - 0.5, weighted; high for cyclic homophonic (up to constant relabel)"""
    occ=collections.defaultdict(list)
    for i,s in enumerate(c): occ[s].append(i)
    perfect=0; tot=0.0
    for s in range(M):
        t=(s+1)%M
        seq=sorted([(i,0) for i in occ[s]]+[(i,1) for i in occ[t]])
        lab=[b for _,b in seq]
        if len(lab)<4: continue
        a=sum(1 for x,y in zip(lab,lab[1:]) if x!=y)
        tot+=a-(len(lab)-1)*0.5
        if a==len(lab)-1: perfect+=1
    return perfect, tot
