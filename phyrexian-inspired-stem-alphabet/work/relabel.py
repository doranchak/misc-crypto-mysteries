import sys
# usage: relabel.py in out CLASS=NEW:id,id,...  (ids like 1.7.16 = page1 line7 index16)
fn,out=sys.argv[1],sys.argv[2]; rules=[]
for r in sys.argv[3:]:
    a,ids=r.split(':'); cls,new=a.split('=')
    rules.append((cls,new,set(ids.split(','))))
L=[]
for ln in open(fn):
    p=ln.split()
    if len(p)<3: L.append(ln.rstrip('\n')); continue
    pg=p[0][1]; l=p[1]; t=p[2:]
    for i,q in enumerate(t):
        a,x=q.rsplit('@',1)
        for cls,new,ids in rules:
            if a==cls and '%s.%s.%d'%(pg,l,i) in ids: t[i]=new+'@'+x
    L.append(' '.join([p[0],p[1]]+t))
open(out,'w').write('\n'.join(L)+'\n')
