import lm, itertools
from ct import A,B
A1=A.replace('\u241f','#')
res=[]
def add(name,s): res.append((lm.score(s),name,s))
variants={'A':A1,'rA':A1[::-1],'B':B,'rB':B[::-1]}
for a,b in [('A','B'),('A','rB'),('rA','B'),('rA','rB')]:
    for first in (0,1):
        X,Y=variants[a],variants[b]
        if first: X,Y=Y,X
        for k in range(1,25):
            for rc in (0,1):
                out=[]; i=0
                while i<max(len(X),len(Y)):
                    cx=X[i:i+k]; cy=Y[i:i+k]
                    if rc: cx,cy=cx[::-1],cy[::-1]
                    out.append(cx+cy); i+=k
                add(f'chunk {a},{b} first={first} k={k} rc={rc}',''.join(out))
        # concatenation then rail fence / columnar simple
for name,C in [('A+B',A1+B),('A+ +B',A1+' '+B),('B+A',B+A1),('rev(A+B)',(A1+B)[::-1])]:
    n=len(C)
    for w in range(2,49):
        # read columns: write rows of width w, read column-wise (decrypt simple columnar w/ identity key)
        rows=[C[i:i+w] for i in range(0,n,w)]
        add(f'{name} cols w={w}',''.join(r[j] for j in range(w) for r in rows if j<len(r)))
        # inverse
        h=-(-n//w); out=['']*n
        # fill columns
        idx=0; grid={}
        full=n%w or w
        for j in range(w):
            hh=h if j<full else h-1
            for r in range(hh): grid[(r,j)]=C[idx]; idx+=1
        add(f'{name} invcols w={w}',''.join(grid[(r,j)] for r in range(h) for j in range(w) if (r,j) in grid))
    for rails in range(2,20):
        # rail fence decrypt
        pat=[]; r=0; d=1
        for i in range(n):
            pat.append(r)
            if rails>1:
                if r==0: d=1
                elif r==rails-1: d=-1
                r+=d
        order=sorted(range(n),key=lambda i:(pat[i],i))
        out=['']*n
        for c,i in zip(C,order): out[i]=c
        add(f'{name} railfence-dec {rails}',''.join(out))
        add(f'{name} railfence-enc {rails}',''.join(C[i] for i in order))
    for step in range(2,n):
        import math
        if math.gcd(step,n)==1:
            add(f'{name} skip {step}',''.join(C[(i*step)%n] for i in range(n)))
res.sort(reverse=True)
for s,nm,t in res[:15]: print(round(s,3),nm)
print(res[0][2])
