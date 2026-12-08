def order(key):
    return sorted(set(key))
def encrypt(pt, key):
    w=len(key); rows=[pt[i:i+w] for i in range(0,len(pt),w)]
    out=[]
    for ch in order(key):
        cols=[j for j,k in enumerate(key) if k==ch]
        for r in rows:
            for j in cols:
                if j<len(r): out.append(r[j])
    return ''.join(out)
def decrypt(ct, key):
    w=len(key); n=len(ct); nrows=-(-n//w)
    cells=[(r,j) for r in range(nrows) for j in range(w) if r*w+j<n]
    grid={}; i=0
    for ch in order(key):
        cols=[j for j,k in enumerate(key) if k==ch]
        for r in range(nrows):
            for j in cols:
                if r*w+j<n: grid[(r,j)]=ct[i]; i+=1
    return ''.join(grid[c] for c in cells)
if __name__=='__main__':
    ct=open('ct.txt').read().replace(' ','').strip()
    pt=decrypt(ct,'DAVIDORANCHAK'); print(pt)
    print(encrypt(pt,'DAVIDORANCHAK')==ct)
    g=' '.join(encrypt(pt,'DAVIDORANCHAK')[i:i+5] for i in range(0,141,5)); print(g)
    print(g==open('ct.txt').read().strip())
