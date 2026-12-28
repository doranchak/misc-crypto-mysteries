import sys,json,collections
tag=sys.argv[1]; thr=30
G=json.load(open(f'results/glyphs_{tag}.json'))
rows=collections.defaultdict(list)
for g in G: rows[round(g['y'])].append(g)
out=[]
for y in sorted(rows):
    r=sorted(rows[y],key=lambda g:g['x'])
    s=[]
    for g in r:
        b=''.join('?' if v is None else ('1' if v>thr else '0') for v in g['vals'])
        s.append(b)
    out.append((y,[round(g['x']) for g in r],s,[g['layer'] for g in r]))
    print(y, r[0]['x'].__round__(), ' '.join(s))
json.dump(out,open(f'results/grid_{tag}.json','w'))
