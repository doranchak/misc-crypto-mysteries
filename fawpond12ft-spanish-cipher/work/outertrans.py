import sys;sys.path.insert(0,'.')
import numpy as np, itertools, lm
ct=''.join(c for c in open('ct.txt').read() if c.isalpha())
C=np.array([ord(c)-65 for c in ct]); n=len(C)
PER=range(2,16)
def pic_batch(X):  # X: (m, n) candidate texts -> max over periods of mean column IC
    m=X.shape[0]; best=np.zeros(m)
    oh=np.eye(26,dtype=np.int32)[X]  # m,n,26
    for p in PER:
        tot=np.zeros(m); 
        for k in range(p):
            col=oh[:,k::p,:].sum(1); L=col.sum(1)
            tot+= (col*(col-1)).sum(1)/(L*(L-1))
        best=np.maximum(best,tot/p)
    return best
def columnar_perm(order,n):
    # ciphertext written by reading columns in 'order' from a grid of width w filled row-wise
    w=len(order); rows=-(-n//w); full=n%w or w
    lens=[rows if c<full else rows-1 for c in range(w)]
    idx=[];pos=0
    colstart={}
    for c in sorted(range(w),key=lambda c:order[c]):
        colstart[c]=pos; pos+=lens[c]
    # plaintext position r*w+c comes from ct index colstart[c]+r
    P=np.empty(n,int)
    for i in range(n):
        r,c=divmod(i,w); P[i]=colstart[c]+r
    return P
res=[]
for w in range(2,10):
    perms=list(itertools.permutations(range(w)))
    for s in range(0,len(perms),5000):
        batch=perms[s:s+5000]
        idx=np.array([columnar_perm(o,n) for o in batch])
        # undo: plaintext[i]=C[idx[i]] ; also inverse direction
        X1=C[idx]
        inv=np.argsort(idx,axis=1); X2=C[inv]
        for X,tag in ((X1,'undo'),(X2,'redo')):
            v=pic_batch(X); j=int(np.argmax(v)); res.append((v[j],'col',w,batch[j],tag))
# rail fence
def rail_idx(n,r,off=0):
    cyc=2*(r-1); rows=[(((i+off)%cyc) if ((i+off)%cyc)<r else cyc-((i+off)%cyc)) for i in range(n)]
    order=sorted(range(n),key=lambda i:(rows[i],i)); return np.array(order)
for r in range(2,25):
    for off in range(2*(r-1)):
        o=rail_idx(n,r,off); X1=np.zeros(n,int); X1[o]=C  # undo: ct is read row by row
        X2=C[o]
        for X,tag in ((X1,'undo'),(X2,'redo')):
            v=pic_batch(X[None,:])[0]; res.append((v,'rail',r,off,tag))
# scytale / simple columns already in columnar identity; reversed
v=pic_batch(C[::-1][None,:])[0]; res.append((v,'rev',0,0,''))
res.sort(key=lambda x:-x[0])
for r in res[:8]: print(round(float(r[0]),4),r[1:])
print('identity',round(float(pic_batch(C[None,:])[0]),4))
