import sys, collections
toks=[]
for ln in open(sys.argv[1]):
    p=ln.split()
    if len(p)<3: continue
    t=[(a,int(x)) for a,x in (q.rsplit('@',1) for q in p[2:])]
    toks.append(t)
top_only={'c','k'}; bot_only={'r','J','L','|_'}
pairs=collections.Counter(); dist=collections.defaultdict(list)
for t in toks:
    for (a,xa),(b,xb) in zip(t,t[1:]):
        pairs[(a,b)]+=1; dist[(a,b)].append(xb-xa)
for s in ['r','J','L','c','k']:
    pre=collections.Counter(); post=collections.Counter()
    for (a,b),v in pairs.items():
        if b==s: pre[a]+=v
        if a==s: post[b]+=v
    print(s,'PRE',pre.most_common(10)); print(s,'POST',post.most_common(10))
for k in [('k','r'),('r','k'),('c','r'),('r','c'),('c','J'),('c','L'),('k','J'),('r','g'),('g','r')]:
    print(k,pairs[k],sorted(dist[k]))
