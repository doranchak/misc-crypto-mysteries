import json, itertools
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
rows=sorted(set(r for r,h in col))
grid=[[ (r,h) for h in sorted(h for rr,h in col if rr==r)] for r in rows]
A24='ABCDEFGHIKLMNOPQRSTUWXYZ'  # I=J, U=V
def b24(c):
    c={'J':'I','V':'U'}.get(c,c); return format(A24.index(c),'05b')
e=''.join(b24(c) for c in 'ENDLESS')
D=[(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)]
paths={}
for cn,g in {'all':grid,'core':[row[1:] for row in grid[1:-1]],'notop':grid[1:]}.items():
    RR=len(g);CC=len(g[0])
    paths[cn+'row']=[g[i][j] for i in range(RR) for j in range(CC)]
    paths[cn+'bous']=[g[i][j if i%2==0 else CC-1-j] for i in range(RR) for j in range(CC)]
    paths[cn+'col']=[g[i][j] for j in range(CC) for i in range(RR)]
    paths[cn+'cbous']=[g[i if j%2==0 else RR-1-i][j] for j in range(CC) for i in range(RR)]
hits=0
for n,p in paths.items():
    for rev in (0,1):
        pp=p[::-1] if rev else p
        s=''.join('1' if col[c]=='G' else '0' for c in pp)
        for ss in (s, s.translate(str.maketrans('01','10'))):
            if e in ss or e[:20] in ss: print('hit',n,rev); hits+=1
print('hits',hits)
