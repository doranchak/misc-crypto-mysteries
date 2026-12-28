# ENDLESS under frequency-ordered alphabets along rows/cols/diagonals/spirals (exact or >=6/7)
import json, itertools
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
rows=sorted(set(r for r,h in col))
grid=[[ (r,h) for h in sorted(h for rr,h in col if rr==r)] for r in rows]
D=[(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)]
orders=['ETAOINSHRDLCUMWFGYPBVKJXQZ','ETAOINSHRDLUCMFWYPVBGKJQXZ','ETAONRISHDLFCMUGYPWBVKXJQZ','EARIOTNSLCUDPMHGBFYWKVXZJQ','ETAOINSRHDLUCMFYWGPBVKXQJZ','ETAOINSRHLDCUMFPGWYBVKXJQZ']
pats=[[o.index(c)+1 for c in 'ENDLESS'] for o in orders]
streams=[]
def add_lines(L,tag):
    for bous in (0,1):
        LL=[l[::-1] if bous and i%2 else l for i,l in enumerate(L)]
        for rev in (0,1):
            L2=[l[::-1] for l in LL[::-1]] if rev else LL
            s=[col[c] for l in L2 for c in l]
            streams.append((tag,bous,rev,'s',[len(list(g)) for _,g in itertools.groupby(s)]))
            pl=[]
            for l in L2: pl+=[len(list(g)) for _,g in itertools.groupby(col[c] for c in l)]
            streams.append((tag,bous,rev,'p',pl))
for cn,g in {'all':grid,'core':[row[1:] for row in grid[1:-1]]}.items():
    add_lines(g,cn+'row'); add_lines([[g[i][j] for i in range(len(g))] for j in range(len(g[0]))],cn+'col')
for ax in ('d1','d2'):
    gr={}
    for (r,h) in col:
        k=h+r if ax=='d1' else h-r
        gr.setdefault(k,[]).append((r,(r,h)))
    add_lines([[c for _,c in sorted(v)] for k,v in sorted(gr.items())],ax)
def ring(center,k,d0,cw):
    if k==0: return [center]
    r,h=center[0]+D[d0][0]*k, center[1]+D[d0][1]*k; out=[]
    for i in range(6):
        dd=D[(d0+2+i)%6] if not cw else D[(d0-2-i)%6]
        for _ in range(k): out.append((r,h)); r+=dd[0]; h+=dd[1]
    return out
for center in col:
    for d0 in range(6):
        for cw in (0,1):
            p=[c for k in range(16) for c in ring(center,k,d0,cw) if c in col]
            s=[col[c] for c in p]
            streams.append(('sp',center,d0,cw,[len(list(g)) for _,g in itertools.groupby(s)]))
            streams.append(('spr',center,d0,cw,[len(list(g)) for _,g in itertools.groupby(s[::-1])]))
hits=[]
for st in streams:
    rl=st[-1]
    for pi,p in enumerate(pats):
        for i in range(len(rl)-6):
            m=sum(a==b for a,b in zip(rl[i:i+7],p))
            if m>=6: hits.append((m,pi,st[:-1],i))
print(len(hits)); print(hits[:10])
