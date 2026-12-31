import sys, json, subprocess
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from leaflocker_grids import GRIDS
CL = {'Balloch':'014r3ru3','Blarney':'92y4ru99','Bolton':'8u3s3y11','Bootham':'6rs527r5','Brasenose':'5ru51u68','Caerphilly':'62s47y74'}
def enc(t):
    out = subprocess.run(['node',__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'bwip_enc.js'),t],capture_output=True,text=True).stdout.split('\n')[1:]
    return [list(map(int,l)) for l in out if l.strip()]
def variants(g):
    import numpy as np
    a=np.array(g)
    for k in range(4):
        r=np.rot90(a,k); yield f'rot{k*90}',r; yield f'rot{k*90}+flip',np.fliplr(r)
import os as _os
OUT = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'out')
import numpy as np
for k,g in GRIDS.items():
    e=np.array(enc(CL[k]))
    best=None
    for nm,v in variants(g):
        if v.shape!=e.shape: continue
        d=int((v!=e).sum())
        if best is None or d<best[0]: best=(d,nm)
    print(k, CL[k], 'holes', int(np.array(g).sum()), 'enc holes', int(e.sum()), 'best mismatch', best)
