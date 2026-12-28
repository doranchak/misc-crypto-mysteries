import sys
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/work')
from qg import pc
L1="QDYGDUETYBKQIJDNQKVIEAUJOK";L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
def rank(key):
    order=sorted(range(len(key)),key=lambda i:(key[i],i))
    return order  # order[k] = column read k-th
def col_dec(c,order,w):
    n=len(c);rows=-(-n//w);full=n%w or w
    lens=[rows if (i<full or n%w==0) else rows-1 for i in range(w)]
    cols=[None]*w;p=0
    for col in order:
        cols[col]=c[p:p+lens[col]];p+=lens[col]
    return ''.join(cols[j][r] for r in range(rows) for j in range(w) if r<len(cols[j]))
def col_enc(pl,order,w):
    return ''.join(pl[col::w] for col in order)
keys={'L1':L1,'L1r':L1[::-1]}
texts={'L2':L2,'L3':L3,'L23':L2+L3,'L32':L3+L2,'L23r':(L2+L3)[::-1]}
res=[]
for kn,k in keys.items():
    o=rank(k); w=len(k)
    # also inverse permutation and descending
    inv=[0]*w
    for i,x in enumerate(o): inv[x]=i
    for on,order in [('o',o),('inv',inv),('desc',o[::-1])]:
        for tn,t in texts.items():
            p=col_dec(t,order,w); res.append((pc(p),kn,on,tn,'dec',p))
            p=col_enc(t,order,w); res.append((pc(p),kn,on,tn,'enc',p))
res.sort(reverse=True)
for r in res[:8]: print(f'{r[0]:.3f} {r[1]} {r[2]} {r[3]} {r[4]} {r[5][:40]}')
