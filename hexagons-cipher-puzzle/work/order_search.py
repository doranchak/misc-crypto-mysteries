# Try many linear reading orders; look for run-length pattern of ENDLESS
import json
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
vis={(c['r'],c['h']):c['vis'] for c in cells}
def runs(seq):
    out=[];prev=None
    for x in seq:
        if x==prev: out[-1]+=1
        else: out.append(1); prev=x
    return out
def lines_axis(axis):
    # axis 0: rows (r const), 1: r+h/... diagonals
    groups={}
    for (r,h) in col:
        if axis==0: k=r; o=h
        elif axis==1: k=(h+r)//2 if False else h+r; o=r   # NE-SW diagonal: h+r const? moving (1,-1) keeps h+r
        elif axis==2: k=h-r; o=r                           # moving (1,1) keeps h-r
        elif axis==3: k=h; o=r                              # zigzag columns: h and h+1 alternate - handled below
        groups.setdefault(k,[]).append((o,(r,h)))
    return [ [c for _,c in sorted(v)] for k,v in sorted(groups.items())]
def zigzag_cols():
    # vertical zigzag columns: pair h=2j (even rows) with h=2j+1 (odd rows) or 2j-1
    out=[]
    for s in (1,-1):
        cols=[]
        for j in range(-2,40,2):
            cols.append(sorted([(r,h) for (r,h) in col if (h==j and r%2==0) or (h==j+s and r%2!=0)]))
        out.append(cols)
    return out
target=[5,14,4,12,5,19,19]
orders={}
for ax in (0,1,2):
    L=lines_axis(ax); orders[f'ax{ax}']=L
for i,zc in enumerate(zigzag_cols()): orders[f'zz{i}']=zc
res=[]
for name,L in orders.items():
    for minvis in (0.0,0.5,0.99):
        LL=[[c for c in l if vis[c]>=minvis] for l in L]
        for bous in (0,1):
            for rev_lines in (0,1):
                seqL=[l[::-1] if (bous and i%2) else l for i,l in enumerate(LL)]
                if rev_lines: seqL=seqL[::-1]
                for rev_in in (0,1):
                    s=[col[c] for l in seqL for c in (l[::-1] if rev_in else l)]
                    for perline in (0,1):
                        if perline:
                            rl=[]
                            for l in seqL: rl+=runs([col[c] for c in (l[::-1] if rev_in else l)])
                        else: rl=runs(s)
                        for off in (0,-1,1):
                            t=[x+off for x in target]
                            for i in range(len(rl)-6):
                                m=sum(a==b for a,b in zip(rl[i:i+7],t))
                                if m>=4: res.append((m,name,minvis,bous,rev_lines,rev_in,perline,off,i,rl[i:i+7]))
res.sort(key=lambda x:-x[0])
print(len(res))
for r in res[:15]: print(r)
