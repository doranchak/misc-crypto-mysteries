import sys,collections,os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data')
def ic(s):
    c=collections.Counter(s);n=len(s)
    return sum(v*(v-1) for v in c.values())/(n*(n-1)) if n>1 else 0
for i in range(1,11):
    s=open(f'{D}/pk{i}.txt').read().strip()
    c=collections.Counter(s)
    per=[]
    for p in range(1,27):
        vals=[ic(s[k::p]) for k in range(p)]
        per.append((p,sum(vals)/p))
    best=sorted(per,key=lambda x:-x[1])[:5]
    missing=''.join(ch for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if ch not in c)
    print(f'PK{i} len={len(s)} IC={ic(s)*26:.3f} uniq={len(c)} missing={missing!r} top={"".join(k for k,_ in c.most_common(8))}')
    print('   periodIC*26:',' '.join(f'{p}:{v*26:.2f}' for p,v in best))
