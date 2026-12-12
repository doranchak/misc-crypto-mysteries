import json, sys, numpy as np
g = np.array(json.load(open(sys.argv[1])))
def gf2rank(M):
    M = M.copy()%2; r=0
    rows, cols = M.shape
    for c in range(cols):
        p = None
        for i in range(r, rows):
            if M[i,c]: p=i; break
        if p is None: continue
        M[[r,p]] = M[[p,r]]
        for i in range(rows):
            if i!=r and M[i,c]: M[i]^=M[r]
        r+=1
    return r
print('gf2 rank', gf2rank(g), 'real rank', np.linalg.matrix_rank(g))
print('col values (top=MSB):', [int(''.join(map(str,g[:,c])),2) for c in range(17)])
print('col values (bottom=MSB):', [int(''.join(map(str,g[::-1,c])),2) for c in range(17)])
print('row values (left=MSB):', [int(''.join(map(str,r)),2) for r in g])
print('row values (right=MSB):', [int(''.join(map(str,r[::-1])),2) for r in g])
print('col sums', g.sum(0).tolist(), 'row sums', g.sum(1).tolist(), 'total', g.sum())
# connected components of lavender and background
from scipy.ndimage import label
for v,nm in [(1,'lav'),(0,'bg')]:
    for st,snm in [(None,'4conn'),(np.ones((3,3)),'8conn')]:
        lab,n = label(g==v, structure=st)
        sizes = [int((lab==i).sum()) for i in range(1,n+1)]
        print(nm, snm, n, sizes)
