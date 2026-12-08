from ng import *
N=len(CT)
res=[]
def add(name,s): res.append((score(s),name,s))
add('raw',CT); add('rev',CT[::-1])
# rail fence decrypt
def rail_pattern(n,r,off=0):
    cyc=2*(r-1); rows=[]
    for i in range(n):
        p=(i+off)%cyc; rows.append(p if p<r else cyc-p)
    return rows
def rail_dec(c,r,off=0):
    rows=rail_pattern(len(c),r,off)
    order=sorted(range(len(c)),key=lambda i:(rows[i],i))
    out=['']*len(c)
    for k,i in enumerate(order): out[i]=c[k]
    return ''.join(out)
for r in range(2,30):
    for off in range(2*(r-1)):
        for nm,c in (('f',CT),('r',CT[::-1])):
            p=rail_dec(c,r,off); add(f'rail r={r} off={off} {nm}',p); add(f'rail r={r} off={off} {nm} rev',p[::-1])
# skip / decimation
for k in range(1,N):
    import math
    if math.gcd(k,N)==1:
        p=''.join(CT[(i*k)%N] for i in range(N)); add(f'decim {k}',p)
# columnar read with width w, no key (scytale), both directions, incomplete grid
for w in range(2,71):
    rows=-(-N//w); full=N%w or w
    # write by columns into w cols (cols 0..full-1 have 'rows' letters)
    cols=[];i=0
    for c in range(w):
        L=rows if c<full else rows-1
        cols.append(CT[i:i+L]); i+=L
    p=''.join(cols[c][r] for r in range(rows) for c in range(w) if r<len(cols[c])); add(f'scytale w={w}',p)
res.sort(reverse=True)
for s,n,p in res[:15]: print(round(s,3),n)
