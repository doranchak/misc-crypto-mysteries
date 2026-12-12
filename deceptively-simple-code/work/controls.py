# Control: how often does a RANDOM 7x17 pattern have a parity-rule preimage with empty font gutters
# (rows 0,6 and columns 0,4,8,12,16)? Monte Carlo + analytic bound.
import numpy as np, sys
rng = np.random.default_rng(1)
R, C, N = 7, 17, 119
A = np.zeros((N,N), dtype=np.uint8)
for r in range(R):
    for c in range(C):
        for dr in (-1,0,1):
            for dc in (-1,0,1):
                if (dr or dc) and 0<=r+dr<R and 0<=c+dc<C: A[r*C+c,(r+dr)*C+c+dc]=1
gut = np.zeros((R,C),bool); gut[[0,6],:]=True; gut[:,[0,4,8,12,16]]=True; gut=gut.flatten()
# random font-free preimages: the forward map is linear, so a random image's preimage (if any) is a random
# coset {x, x^k}; sample x uniformly and check gutters for x and x^k.
k = np.zeros((R,C),np.uint8); k[0::2,0::2]=1; k=k.flatten()
assert not (A.astype(int)@k%2).any()
trials=10**6; hits=0
X = rng.integers(0,2,(trials,N),dtype=np.uint8)
g0 = ~(X[:,gut].any(1)); g1 = ~((X^k)[:,gut].any(1))
hits = int((g0|g1).sum())
print(f'random cosets with an empty-gutter member: {hits}/{trials}; analytic p = 2*2^-{gut.sum()} = {2*2.0**-gut.sum():.2e}')
