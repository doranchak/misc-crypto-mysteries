import json,sys
rows=json.load(open(sys.argv[1]))
norm=lambda t: 'Y' if t=='[Y]' else t
syms=sorted({norm(t) for r in rows for t in r if t not in 'B+'})
json.dump(syms,open('results/symbols.json','w'))
idx={s:i+1 for i,s in enumerate(syms)}
def build(order):
    out=[]
    for i,r in enumerate(rows):
        rr=[norm(t) for t in r]
        if order=='boustro' and i%2==0: rr=rr[::-1]   # 1-based rows 4,6,8.. (i=3,5,7) L->R
        if order=='rl': rr=rr[::-1]
        out+=rr
    if order=='rev': out=out[::-1]
    return [t for t in out if t not in ('B','+')]
for o in ['lr','boustro','rl','rev']:
    s=build(o)
    open(f'work/c_{o}.txt','w').write(' '.join(str(idx[t]) for t in s)+'\n')
    print(o,len(s))
print(idx)
