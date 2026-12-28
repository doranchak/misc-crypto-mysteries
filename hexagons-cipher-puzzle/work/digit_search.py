# Search digit-style encodings of ENDLESS in run streams (rows/cols/diagonals/spirals)
import json, itertools
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
vis={(c['r'],c['h']):c['vis'] for c in cells}
rows=sorted(set(r for r,h in col))
grid=[[ (r,h) for h in sorted(h for rr,h in col if rr==r)] for r in rows]
D=[(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)]
vals=[5,14,4,12,5,19,19]
pats={
 'mod10':[v%10 for v in vals],
 'digits':[int(ch) for v in vals for ch in str(v)],
 'pad+1':[int(ch)+1 for v in vals for ch in f'{v:02d}'],
 'pad0=10':[int(ch) if ch!='0' else 10 for v in vals for ch in f'{v:02d}'],
 'A1':vals,'Z1':[27-v for v in vals],
 'ETAOIN':[ 'ETAOINSHRDLCUMWFGYPBVKJXQZ'.index(c)+1 for c in 'ENDLESS'],
 'ETAOIN2':[ 'ETAOINSRHLDCUMFPGWYBVKXJQZ'.index(c)+1 for c in 'ENDLESS'],
}
lines={}
for cn,g in {'all':grid,'core':[row[1:] for row in grid[1:-1]],'notop':grid[1:]}.items():
    lines[cn+'row']=g
    lines[cn+'col']=[[g[i][j] for i in range(len(g))] for j in range(len(g[0]))]
for ax in ('d1','d2'):
    gr={}
    for (r,h) in col:
        k=h+r if ax=='d1' else h-r
        gr.setdefault(k,[]).append((r,(r,h)))
    lines[ax]=[[c for _,c in sorted(v)] for k,v in sorted(gr.items())]
streams={}
for name,L in lines.items():
    for bous in (0,1):
        LL=[l[::-1] if bous and i%2 else l for i,l in enumerate(L)]
        for rev in (0,1):
            L2=[l[::-1] for l in LL[::-1]] if rev else LL
            s=[col[c] for l in L2 for c in l]
            streams[(name,bous,rev,'s')]=[len(list(g)) for _,g in itertools.groupby(s)]
            pl=[]
            for l in L2: pl+=[len(list(g)) for _,g in itertools.groupby(col[c] for c in l)]
            streams[(name,bous,rev,'p')]=pl
hits=[]
for key,rl in streams.items():
    for pn,p in pats.items():
        n=len(p)
        for i in range(len(rl)-n+1):
            m=sum(a==b for a,b in zip(rl[i:i+n],p))
            if m>=n-1: hits.append((m,n,pn,key,i))
print(len(hits)); print(hits[:20])
print('--- pair codes')
def poly(alpha,w,c):
    i=alpha.index(c); return [i//w+1,i%w+1]
P5='ABCDEFGHIKLMNOPQRSTUVWXYZ'; P6='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
T9={'A':(2,1),'B':(2,2),'C':(2,3),'D':(3,1),'E':(3,2),'F':(3,3),'G':(4,1),'H':(4,2),'I':(4,3),'J':(5,1),'K':(5,2),'L':(5,3),'M':(6,1),'N':(6,2),'O':(6,3),'P':(7,1),'Q':(7,2),'R':(7,3),'S':(7,4),'T':(8,1),'U':(8,2),'V':(8,3),'W':(9,1),'X':(9,2),'Y':(9,3),'Z':(9,4)}
pats2={}
pats2['poly5']=[x for c in 'ENDLESS' for x in poly(P5,5,c)]
pats2['poly5T']=[x for c in 'ENDLESS' for x in poly(P5,5,c)[::-1]]
pats2['poly6']=[x for c in 'ENDLESS' for x in poly(P6,6,c)]
pats2['poly6T']=[x for c in 'ENDLESS' for x in poly(P6,6,c)[::-1]]
pats2['t9']=[x for c in 'ENDLESS' for x in T9[c]]
pats2['t9T']=[x for c in 'ENDLESS' for x in T9[c][::-1]]
hits=[]
for key,rl in streams.items():
    for pn,p in pats2.items():
        n=len(p)
        for i in range(len(rl)-n+1):
            m=sum(a==b for a,b in zip(rl[i:i+n],p))
            if m>=n-3: hits.append((m,n,pn,key,i))
hits.sort(key=lambda x:-x[0]); print(len(hits)); print(hits[:10])
