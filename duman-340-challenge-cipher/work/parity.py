import collections, random, sys
c=[int(x) for x in open(sys.argv[1]).read().split()]
N=len(c)
def coinc(c,p):
    same=diff=0; ns=nd=0
    for i in range(N):
        for j in range(i+1,N):
            if (j-i)%p==0: ns+=1; same+= c[i]==c[j]
            else: nd+=1; diff+= c[i]==c[j]
    return same/ns, diff/nd, same, ns
for p in range(2,13):
    a,b,s,ns=coinc(c,p)
    # null via shuffles
    print(p, f'{a:.4f} {b:.4f} ratio {a/b:.2f} same={s}/{ns}')
# repeated bigram distance parity, n-gram repeats
def repdist(c,n=2):
    pos=collections.defaultdict(list)
    for i in range(N-n+1): pos[tuple(c[i:i+n])].append(i)
    d=[]
    for v in pos.values():
        for a in range(len(v)):
            for b in range(a+1,len(v)): d.append(v[b]-v[a])
    return d
d=repdist(c)
print('bigram repeat distances', sorted(d))
for m in [2,3,4,6,7,12,14,21,28,42,84]:
    print(m, sum(1 for x in d if x%m==0), len(d))
