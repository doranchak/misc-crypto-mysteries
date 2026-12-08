import pickle,collections,sys,json
SP=sys.argv[1]
ct=open(f'{SP}/hs/big_rev.txt').read().split()
best=sorted(open(f'{SP}/hs/out/big_rev.out').read().split('\n')[:-1],key=lambda l:-float(l.split()[0]))[0].split()[1]
m=collections.defaultdict(collections.Counter)
for c,p in zip(ct,best): m[int(c)][p]+=1
key={c:v.most_common(1)[0][0] for c,v in m.items()}
json.dump({str(k):v for k,v in key.items()},open('work/key_solver.json','w'))
seq=pickle.load(open('work/seq.pkl','rb'))
SMALL={45,3,37,0,9,11,16,29,40,63,68,13}
for p in [14,13]:
  for c in range(8,0,-1):
    L=[it for it in seq if it['page']==p and it['col']==c]
    if not L: continue
    rows=collections.OrderedDict()
    for it in L: rows.setdefault(it['row'],[]).append(it)
    out=[]
    for r in reversed(list(rows)):
        out.append(''.join(('·' if it['t'] in SMALL else key.get(it['t'],'?')) for it in rows[r]))
    print(p,c,' '.join(out))
