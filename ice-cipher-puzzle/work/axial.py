import json,numpy as np
def to_axial(E, L):
    """returns per-layer list of edges as ((i1,j1),(i2,j2)) in L-lattice axial coords: p = o + i*v + j*u,
    u=(0,L) down, v=(L*sqrt3/2,-L/2) up-right"""
    u=np.array([0,L]); v=np.array([L*np.sqrt(3)/2,-L/2]); M=np.linalg.inv(np.array([v,u]).T)
    out={}
    for c in range(3):
        ed=[e for e in E if e['c']==c]
        if not ed: continue
        o=np.array(ed[0]['p'])
        res=[]
        for e in ed:
            a=M@(np.array(e['p'])-o); b=M@(np.array(e['q'])-o)
            A=tuple(int(round(t)) for t in a); B=tuple(int(round(t)) for t in b)
            assert max(abs(a-np.round(a)).max(),abs(b-np.round(b)).max())<0.15,(a,b)
            res.append((A,B,e['cl']))
        out[c]=(o,res)
    return out
