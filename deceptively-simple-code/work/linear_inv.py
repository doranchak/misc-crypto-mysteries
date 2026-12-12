# Test: G = K (*) P over GF(2) for several kernels/boundaries; solve for P, report solution space and
# how "font-like" P is (zero margins on the 3x5-font layout: border rows 0,6 and cols 0,4,8,12,16).
import json, sys, numpy as np, itertools
g = np.array(json.load(open(sys.argv[1])))
R, C = g.shape
N = R*C
kernels = {
 'plus_c': [(0,0),(1,0),(-1,0),(0,1),(0,-1)],
 'plus_noc': [(1,0),(-1,0),(0,1),(0,-1)],
 'moore_c': [(a,b) for a in (-1,0,1) for b in (-1,0,1)],
 'moore_noc': [(a,b) for a in (-1,0,1) for b in (-1,0,1) if (a,b)!=(0,0)],
 'diag_c': [(0,0),(1,1),(-1,-1),(1,-1),(-1,1)],
 'diag_noc': [(1,1),(-1,-1),(1,-1),(-1,1)],
 'h3': [(0,-1),(0,0),(0,1)], 'v3': [(-1,0),(0,0),(1,0)],
 'h2noc': [(0,-1),(0,1)], 'v2noc': [(-1,0),(1,0)],
 'right': [(0,0),(0,1)], 'left':[(0,0),(0,-1)], 'down':[(0,0),(1,0)], 'up':[(0,0),(-1,0)],
 'sq2': [(0,0),(0,1),(1,0),(1,1)],
}
def build(kern, torus):
    A = np.zeros((N,N), dtype=np.uint8)
    for r in range(R):
        for c in range(C):
            i = r*C+c
            for dr,dc in kern:
                rr, cc = r+dr, c+dc
                if torus: rr%=R; cc%=C
                elif not (0<=rr<R and 0<=cc<C): continue
                A[i, rr*C+cc] ^= 1
    return A
def solve_gf2(A, b):
    A = A.copy(); b = b.copy(); n = A.shape[1]
    M = np.concatenate([A, b[:,None]], axis=1).astype(np.uint8)
    piv = []; r = 0
    for c in range(n):
        p = next((i for i in range(r, M.shape[0]) if M[i,c]), None)
        if p is None: continue
        M[[r,p]] = M[[p,r]]
        for i in range(M.shape[0]):
            if i!=r and M[i,c]: M[i]^=M[r]
        piv.append(c); r+=1
    if any(M[i,-1] for i in range(r, M.shape[0])): return None, None
    x = np.zeros(n, dtype=np.uint8)
    for i,c in enumerate(piv): x[c] = M[i,-1]
    free = [c for c in range(n) if c not in piv]
    # nullspace basis
    basis = []
    for f in free:
        v = np.zeros(n, dtype=np.uint8); v[f]=1
        for i,c in enumerate(piv): v[c] = M[i,f]
        basis.append(v)
    return x, basis
margin = np.zeros((R,C),bool); margin[0,:]=margin[-1,:]=True
for c in (0,4,8,12,16): margin[:,c]=True
out = open(sys.argv[2],'w')
for name,k in kernels.items():
    for torus in (False, True):
        A = build(k, torus)
        for steps in (1,2,3):
            Ak = np.eye(N, dtype=np.uint8)
            for _ in range(steps): Ak = (Ak.astype(int) @ A.astype(int) % 2).astype(np.uint8)
            x, basis = solve_gf2(Ak, g.flatten().astype(np.uint8))
            if x is None:
                print(f'{name:9s} torus={torus} steps={steps}: no solution'); continue
            # minimise margin ones over nullspace if small
            best = x; bestm = (x.reshape(R,C)&margin).sum()
            if len(basis) <= 16:
                for coeffs in itertools.product((0,1), repeat=len(basis)):
                    v = x.copy()
                    for cf,bv in zip(coeffs,basis):
                        if cf: v ^= bv
                    m = (v.reshape(R,C)&margin).sum()
                    if m < bestm: best, bestm = v, m
            P = best.reshape(R,C)
            print(f'{name:9s} torus={torus} steps={steps}: nullity={len(basis)} margin_ones={bestm} ones={P.sum()}')
            out.write(f'== {name} torus={torus} steps={steps} nullity={len(basis)} margin_ones={bestm}\n')
            for row in P: out.write(''.join('#' if v else '.' for v in row)+'\n')
