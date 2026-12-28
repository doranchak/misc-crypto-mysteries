import sys,itertools
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/work')
from qg import score,pc
L1="QDYGDUETYBKQIJDNQKVIEAUJOK";L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
texts={'L2':L2,'L3':L3,'L23':L2+L3,'L32':L3+L2,'L2r':L2[::-1],'L3r':L3[::-1],'L23r':(L2+L3)[::-1]}
res=[]
def railfence_dec(c,r,off=0):
    n=len(c)
    # pattern positions
    per=2*(r-1)
    rows=[]
    for i in range(n):
        p=(i+off)%per
        rows.append(p if p<r else per-p)
    order=sorted(range(n),key=lambda i:(rows[i],i))
    out=['']*n
    for k,i in enumerate(order): out[i]=c[k]
    return ''.join(out)
for name,t in texts.items():
    n=len(t)
    for r in range(2,25):
        for off in range(2*(r-1)):
            p=railfence_dec(t,r,off); res.append((pc(p),name,f'rail{r}o{off}',p))
    # skip / decimation
    for k in range(2,n):
        for start in range(1):
            p=''.join(t[(start+i*k)%n] for i in range(n))
            if len(set((i*k)%n for i in range(n)))==n: res.append((pc(p),name,f'skip{k}',p))
    # columnar read by columns in order (identity key) i.e. write in rows width w, read cols -> decrypt
    for w in range(2,n//2+1):
        rows=-(-n//w)
        # decrypt identity-key incomplete columnar: ciphertext = columns read top-down
        full=n%w or w
        cols=[];i=0
        for c in range(w):
            h=rows if (c<full) else rows-1
            if n%w==0: h=rows
            cols.append(t[i:i+h]); i+=h
        p=''.join(cols[c][r] for r in range(rows) for c in range(w) if r<len(cols[c]))
        res.append((pc(p),name,f'colid{w}',p))
        # route: write cols, read rows (inverse)
        p2=''.join(t[r::w] for r in range(w))
        res.append((pc(p2),name,f'rowsread{w}',p2))
res.sort(reverse=True)
with open('/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/results/battery1.txt','w') as f:
    for r in res[:300]: f.write(f'{r[0]:.3f} {r[1]} {r[2]} {r[3]}\n')
for r in res[:15]: print(f'{r[0]:.3f} {r[1]} {r[2]}')
