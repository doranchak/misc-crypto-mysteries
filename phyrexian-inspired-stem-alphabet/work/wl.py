import sys, collections
seq=[]
for ln in open(sys.argv[1]):
    p=ln.split()
    if len(p)<3: continue
    seq += [t.rsplit('@',1)[0] for t in p[2:]] + ['#']
syms=[s for s,_ in collections.Counter(x for x in seq if x not in '#.o').most_common()]
for sp in syms[:14]+[('|/',')')]:
    sps = sp if isinstance(sp,tuple) else (sp,)
    words=[];cur=0
    for x in seq:
        if x in sps or x in '#.': 
            if cur: words.append(cur)
            cur=0
        elif x=='o': pass
        else: cur+=1
    if cur: words.append(cur)
    h=collections.Counter(words); n=len(words)
    print('%-8s n=%3d mean=%.2f '%('+'.join(sps),n,sum(words)/n)+' '.join('%d:%.0f'%(k,100*h[k]/n) for k in range(1,11)), ' max',max(words))
print('English ref: 1:3 2:17 3:21 4:16 5:11 6:9 7:8 8:6 9:4 10:3 mean~4.7')
