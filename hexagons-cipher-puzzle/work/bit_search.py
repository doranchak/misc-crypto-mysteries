# Look for 'endless' encoded as fixed-width binary in many reading orders
import json, string
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
vis={(c['r'],c['h']):c['vis'] for c in cells}
rows=sorted(set(r for r,h in col))
grid=[[ (r,h) for h in sorted(h for rr,h in col if rr==r)] for r in rows]
R=len(grid);C=len(grid[0])
def orders(g):
    RR=len(g);CC=len(g[0])
    yield 'row',[g[i][j] for i in range(RR) for j in range(CC)]
    yield 'bous',[g[i][j if i%2==0 else CC-1-j] for i in range(RR) for j in range(CC)]
    yield 'col',[g[i][j] for j in range(CC) for i in range(RR)]
    yield 'cbous',[g[i if j%2==0 else RR-1-i][j] for j in range(CC) for i in range(RR)]
crops={'all':grid,'core':[row[1:] for row in grid[1:-1]],'notop':grid[1:],'nobot':grid[:-1],
       'core2':[row[1:-1] for row in grid[1:-1]], 'fullonly':None}
words=['ENDLESS']
encs={}
def b(n,w): return format(n,f'0{w}b')
for w in words:
    encs['5bitA1']=''.join(b(ord(c)-64,5) for c in w)
    encs['5bitA0']=''.join(b(ord(c)-65,5) for c in w)
    B64=string.ascii_uppercase+string.ascii_lowercase+string.digits+'+/'
    encs['b64U']=''.join(b(B64.index(c),6) for c in w)
    encs['b64L']=''.join(b(B64.index(c.lower()),6) for c in w)
    encs['b64Cap']=''.join(b(B64.index(c),6) for c in 'Endless')
    encs['7U']=''.join(b(ord(c),7) for c in w); encs['7L']=''.join(b(ord(c.lower()),7) for c in w)
    encs['8U']=''.join(b(ord(c),8) for c in w); encs['8L']=''.join(b(ord(c.lower()),8) for c in w)
    encs['8Cap']=''.join(b(ord(c),8) for c in 'Endless')
    encs['7Cap']=''.join(b(ord(c),7) for c in 'Endless')
hits=[]
for cn,g in crops.items():
    if g is None:
        g=[[c for c in row if vis[c]>=0.99] for row in grid]
        g=[row for row in g if row]
        mn=min(len(r) for r in g); g=[r[:mn] for r in g]
    for on,p in orders(g):
        for rev in (0,1):
            pp=p[::-1] if rev else p
            for pol in ('G1','B1'):
                s=''.join(('1' if col[c]==pol[0] else '0') for c in pp)
                for en,e in encs.items():
                    # also bit-reversed per char
                    if e in s: hits.append((cn,on,rev,pol,en,s.index(e)))
                    k=len(e)//7
                    er=''.join(e[i:i+k][::-1] for i in range(0,len(e),k))
                    if er in s: hits.append((cn,on,rev,pol,en+'-msbrev',s.index(er)))
                    # partial: first 3 chars
                    if e[:3*k] in s: hits.append(('partial3',cn,on,rev,pol,en,s.index(e[:3*k])))
print(len(hits))
for h in hits[:40]: print(h)
