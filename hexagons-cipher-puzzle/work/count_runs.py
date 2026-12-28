# Count number of colour runs along candidate whole-grid paths (target: ~44)
import json
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
rows=sorted(set(r for r,h in col))
grid=[[ (r,h) for h in sorted(h for rr,h in col if rr==r)] for r in rows]  # 23 x 20
R=len(grid); C=len(grid[0]); print(R,C,[len(g) for g in grid])
def runs(seq):
    out=[];prev=None
    for x in seq:
        if x==prev: out[-1]+=1
        else: out.append(1); prev=x
    return out
def rect_spiral(R,C,cw=True):
    top,bot,left,right=0,R-1,0,C-1; out=[]
    while top<=bot and left<=right:
        if cw:
            for j in range(left,right+1): out.append((top,j))
            for i in range(top+1,bot+1): out.append((i,right))
            if top<bot:
                for j in range(right-1,left-1,-1): out.append((bot,j))
            if left<right:
                for i in range(bot-1,top,-1): out.append((i,left))
        else:
            for i in range(top,bot+1): out.append((i,left))
            for j in range(left+1,right+1): out.append((bot,j))
            if left<right:
                for i in range(bot-1,top-1,-1): out.append((i,right))
            if top<bot:
                for j in range(right-1,left,-1): out.append((top,j))
        top+=1;bot-=1;left+=1;right-=1
    return out
def transforms(R,C):
    # 8 symmetries of index grid (start corner variations)
    yield 'id',lambda i,j:(i,j)
    yield 'fh',lambda i,j:(i,C-1-j)
    yield 'fv',lambda i,j:(R-1-i,j)
    yield 'fhv',lambda i,j:(R-1-i,C-1-j)
for crop in ['all','no_top','no_bot','no_lr','core']:
    g=grid
    if crop=='no_top': g=grid[1:]
    if crop=='no_bot': g=grid[:-1]
    if crop=='core': g=[row[1:] for row in grid[1:-1]]
    if crop=='no_lr': g=[row[1:] for row in grid]
    RR=len(g); CC=len(g[0])
    res=[]
    rowm=[g[i][j] for i in range(RR) for j in range(CC)]
    bous=[g[i][j if i%2==0 else CC-1-j] for i in range(RR) for j in range(CC)]
    colm=[g[i][j] for j in range(CC) for i in range(RR)]
    cbous=[g[i if j%2==0 else RR-1-i][j] for j in range(CC) for i in range(RR)]
    for name,p in [('rowmajor',rowm),('boustro',bous),('colmajor',colm),('colboustro',cbous)]:
        res.append((name,len(runs([col[c] for c in p]))))
    for cw in (True,False):
        for tn,t in transforms(RR,CC):
            p=[g[t(i,j)[0]][t(i,j)[1]] for i,j in rect_spiral(RR,CC,cw)]
            res.append((f'spiral cw={cw} {tn}',len(runs([col[c] for c in p]))))
    print(crop,RR,CC,res)
