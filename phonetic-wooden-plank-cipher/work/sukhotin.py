import collections
W=['Y2 IU LA V1 DT SS','BS SS B1 FT HH HK','DT HH HK CC DB FT LA FT','HH HK TB HH',
 'V2 HH V1 HK LA BX HH','PI FT SS AN LA FT LA HK','TB IU',
 'PI HH V1 HK LA V2 CC HH V1 TB SS','Y2 FT CC TB CC Y2 SS']
words=[w.split() for w in W]
cnt=collections.Counter(s for w in words for s in w)
print(sorted(cnt.items(),key=lambda x:-x[1]))
syms=sorted(cnt)
M=collections.defaultdict(int)
for w in words:
    for a,b in zip(w,w[1:]):
        if a!=b: M[a,b]+=1; M[b,a]+=1
rs={s:sum(M[s,t] for t in syms) for s in syms}
V=set()
while True:
    cand=max((s for s in syms if s not in V), key=lambda s: rs[s])
    if rs[cand]<=0: break
    V.add(cand)
    for t in syms:
        if t not in V: rs[t]-=2*M[t,cand]
print('vowels', sorted(V))
for w in words: print(' '.join(('V' if s in V else 'c') for s in w), '   ', ' '.join(w))
# bigram counts
bg=collections.Counter((a,b) for w in words for a,b in zip(w,w[1:]))
print(bg.most_common(12))
