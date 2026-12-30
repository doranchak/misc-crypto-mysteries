import sys, collections
seqs=[]
for ln in open(sys.argv[1]):
    p=ln.split()
    if len(p)<3: continue
    seqs.append([q.rsplit('@',1)[0] for q in p[2:] if q.rsplit('@',1)[0] not in '.o'])
syms=sorted(set(x for s in seqs for x in s))
M=collections.defaultdict(int)
for s in seqs:
    for a,b in zip(s,s[1:]):
        if a!=b: M[(a,b)]+=1; M[(b,a)]+=1
sums={a:sum(M[(a,b)] for b in syms) for a in syms}
vow=[]
while True:
    a=max((x for x in syms if x not in vow), key=lambda x:sums[x])
    if sums[a]<=0: break
    vow.append(a)
    for b in syms:
        if b not in vow: sums[b]-=2*M[(b,a)]
cnt=collections.Counter(x for s in seqs for x in s); N=sum(cnt.values())
print('vowel-like:',vow, 'share %.1f%%'%(100*sum(cnt[v] for v in vow)/N))
