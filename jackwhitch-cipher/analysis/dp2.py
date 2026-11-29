import numpy as np, json, sys
from multiprocessing import Pool
from stroke_fit import *
ANCH = {
 1:((125,141),(1915,208),16),
 2:((128,359),(1440,391),12),
 3:((125,566),(1899,587),16),
 4:((115,767),(1787,780),16),
 5:((106,978),(1901,975),16),
 6:((99,1188),(1915,1168),16),
 7:((93,1405),(1815,1374),16),
 8:((84,1632),(933,1590),10),
}
def y2_nom(r,x):
    (x0,y0),(x1,y1),n = ANCH[r]
    return y0 + (y1-y0)*(x-x0)/(x1-x0)
def cand(args):
    r,C = args
    best=None
    yn = y2_nom(r,C)
    for dy in range(-24,25,6):
        for uy in (47,52):
            for xo in (40,48,56,64):
                s,on,E,U = eval_glyph(C,yn+dy,uy,xo)
                if best is None or s>best[0]: best=(s,on,yn+dy,uy,xo)
    return (C,)+best
def run_row(r):
    (x0,y0),(x1,y1),n = ANCH[r]
    Cs = list(range(max(50,x0-50), min(2060,{1:1960,2:1490,3:1950,4:1940,5:1950,6:1960,7:1910,8:1250}[r]), 3))
    with Pool(8) as p:
        res = p.map(cand, [(r,C) for C in Cs], chunksize=8)
    res = {C:(s,on,y2,uy,xo) for C,s,on,y2,uy,xo in res}
    Cs = sorted(res)
    NEG=-1e18
    dp=[{} for _ in range(n)]; bp=[{} for _ in range(n)]
    for C in Cs:
        if abs(C-x0)<=45: dp[0][C]=res[C][0]
    for k in range(1,n):
        keys=sorted(dp[k-1])
        for C in Cs:
            bestv=NEG; bestp=None
            for Cp in keys:
                d=C-Cp
                if 88<=d<=150:
                    v=dp[k-1][Cp]
                    if v>bestv: bestv=v; bestp=Cp
            if bestp is not None:
                dp[k][C]=bestv+res[C][0]; bp[k][C]=bestp
    XE={1:1915,2:1440,3:1899,4:1890,5:1903,6:1915,7:1862,8:1195}[r]
    cands=[c for c in dp[n-1] if abs(c-XE)<=50]
    Cend = max(cands, key=lambda c:dp[n-1][c])
    path=[Cend]
    for k in range(n-1,0,-1): path.append(bp[k][path[-1]])
    path=path[::-1]
    out=[]
    for C in path:
        s,on,y2,uy,xo = res[C]
        out.append({'C':C,'y2':y2,'uy':uy,'xo':xo,'score':float(s),'on':{k:float(v) for k,v in on.items()}})
    return out
if __name__=='__main__':
    allrows={}
    for r in range(1,9):
        allrows[r]=run_row(r)
        print('row',r,[g['C'] for g in allrows[r]], flush=True)
        json.dump(allrows,open('fit_out4.json','w'))
