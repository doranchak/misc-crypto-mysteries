import sys, collections
seq=[];pos=[]
for ln in open(sys.argv[1]):
    p=ln.split()
    if len(p)<3: continue
    for t in p[2:]:
        a,x=t.rsplit('@',1)
        seq.append(a); pos.append((p[0],p[1],x))
    seq.append('#'); pos.append(None)
n=len(seq)
for L in range(12,3,-1):
    c=collections.defaultdict(list)
    for i in range(n-L+1):
        w=tuple(seq[i:i+L])
        if '#' in w: continue
        c[w].append(i)
    reps=[(w,v) for w,v in c.items() if len(v)>=2]
    reps.sort(key=lambda x:-len(x[1]))
    if reps:
        print('L=',L)
        for w,v in reps[:12]: print('  ',' '.join(w),len(v),[pos[i][0][-1]+'L'+pos[i][1]+'@'+pos[i][2] for i in v])
