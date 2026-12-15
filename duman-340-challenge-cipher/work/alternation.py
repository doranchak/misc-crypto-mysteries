import sys, collections
def load(fn): return [int(x) for x in open(fn).read().split()]
def alt_profile(c, M):
    occ=collections.defaultdict(list)
    for i,s in enumerate(c): occ[s].append(i)
    out=[]
    for s in range(M):
        t=(s+1)%M
        seq=sorted([(i,0) for i in occ[s]]+[(i,1) for i in occ[t]])
        lab=[b for _,b in seq]
        if len(lab)<2: out.append((s,None,len(lab))); continue
        a=sum(1 for x,y in zip(lab,lab[1:]) if x!=y)/(len(lab)-1)
        out.append((s,a,len(lab)))
    return out
c=load(sys.argv[1]); M=int(sys.argv[2]) if len(sys.argv)>2 else 57
prof=alt_profile(c,M)
print(' '.join(f"{s}:{a:.2f}/{n}" if a is not None else f"{s}:-" for s,a,n in prof))
perfect=sum(1 for s,a,n in prof if a==1.0 and n>=4)
print('perfect alternations with >=4 occurrences:', perfect)
