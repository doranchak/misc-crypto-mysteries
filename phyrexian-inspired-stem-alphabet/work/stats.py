import sys, collections
lines=[]
for ln in open(sys.argv[1]):
    p=ln.split()
    if len(p)<3: continue
    toks=[t.rsplit('@',1) for t in p[2:]]
    lines.append((p[0],int(p[1]),[(a,int(b)) for a,b in toks]))
seq=[]
for pg,l,t in lines: seq+= [a for a,b in t]+['#']
c=collections.Counter(a for a in seq if a!='#')
print('total',sum(c.values()),'types',len(c))
for k,v in c.most_common(): print(repr(k),v)
