# Forward check: one generation of the Life-like rule B1357/S1357 ("Replicator": new cell = parity of
# its 8 neighbours) applied to "ZULU" in a 3x5 pixel font on a 7x17 dead-bordered field gives the posted grid.
import json, sys, numpy as np
g = np.array(json.load(open(sys.argv[1])))
FONT = {'Z':["###","..#",".#.","#..","###"], 'U':["#.#","#.#","#.#","#.#","###"], 'L':["#..","#..","#..","#..","###"]}
def render(word):
    P = np.zeros((7,17), dtype=int)
    for k,ch in enumerate(word):
        for r,row in enumerate(FONT[ch]):
            for c,v in enumerate(row):
                P[1+r, 1+4*k+c] = (v=='#')
    return P
def neighbours(P):
    Q = np.pad(P, 1)
    n = np.zeros_like(P)
    for dr in (-1,0,1):
        for dc in (-1,0,1):
            if dr or dc: n += Q[1+dr:1+dr+P.shape[0], 1+dc:1+dc+P.shape[1]]
    return n
def life_like(P, B, S):
    n = neighbours(P)
    return np.where(P==1, np.isin(n, S), np.isin(n, B)).astype(int)
P = render('ZULU')
print('ZULU bitmap:'); print('\n'.join(''.join('#' if v else '.' for v in r) for r in P))
F = life_like(P, [1,3,5,7], [1,3,5,7])
print('Replicator B1357/S1357 one step == posted grid:', bool((F==g).all()), 'mismatches', int((F!=g).sum()))
# controls: other well-known rules, one step
for name,B,S in [('Life B3/S23',[3],[2,3]), ('Fredkin B1357/S02468',[1,3,5,7],[0,2,4,6,8]), ('Seeds B2/S',[2],[]), ('HighLife B36/S23',[3,6],[2,3])]:
    F2 = life_like(P,B,S); print(f'{name}: mismatches {int((F2!=g).sum())}/119')
# torus variant
def neighbours_t(P):
    n = np.zeros_like(P)
    for dr in (-1,0,1):
        for dc in (-1,0,1):
            if dr or dc: n += np.roll(np.roll(P,dr,0),dc,1)
    return n
print('torus also matches:', bool(((neighbours_t(P)%2)==g).all()))
# null vector of the 8-neighbour parity map on a 7x17 dead-bordered field (the 1-dim kernel)
N=119
A=np.zeros((N,N),dtype=np.uint8)
for r in range(7):
    for c in range(17):
        for dr in (-1,0,1):
            for dc in (-1,0,1):
                if (dr or dc) and 0<=r+dr<7 and 0<=c+dc<17: A[r*17+c,(r+dr)*17+c+dc]=1
import itertools
M=A.copy(); piv=[]; rk=0
for c in range(N):
    p=next((i for i in range(rk,N) if M[i,c]),None)
    if p is None: continue
    M[[rk,p]]=M[[p,rk]]
    for i in range(N):
        if i!=rk and M[i,c]: M[i]^=M[rk]
    piv.append(c); rk+=1
free=[c for c in range(N) if c not in piv]
print('rank', rk, 'free', free)
for f in free:
    v=np.zeros(N,dtype=np.uint8); v[f]=1
    for i,c in enumerate(piv): v[c]=M[i,f]
    V=v.reshape(7,17); print('kernel vector (maps to all-zero):'); print('\n'.join(''.join('#' if x else '.' for x in r) for r in V))
    print('alternative preimage = ZULU xor kernel; margin ones:', int(((P^V)[[0,6],:]).sum()))
json.dump(P.tolist(), open(sys.argv[2],'w'))
