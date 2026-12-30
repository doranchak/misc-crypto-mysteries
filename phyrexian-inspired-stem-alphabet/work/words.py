import json, sys, collections
gaps=json.load(open('gaps.json')); thr=int(sys.argv[2])
words=[]
for ln in open(sys.argv[1]):
    p=ln.split()
    if len(p)<3: continue
    runs=gaps['%s %s'%(p[0],p[1])]['runs']
    toks=[(a,int(x)) for a,x in (q.rsplit('@',1) for q in p[2:])]
    cur=[toks[0][0]]; line=[]
    for (a,xa),(b,xb) in zip(toks,toks[1:]):
        best=0
        for s,e in runs:
            lo,hi=max(s,xa),min(e,xb)
            if hi>lo: best=max(best,hi-lo)
        if best>=thr: line.append(cur); cur=[b]
        else: cur.append(b)
    line.append(cur); words+=line
    print(p[0],p[1],' / '.join(' '.join(w) for w in line))
c=collections.Counter(' '.join(w) for w in words)
print([ (k,v) for k,v in c.most_common(30) if v>1])
h=collections.Counter(len(w) for w in words); print(sorted(h.items()))
