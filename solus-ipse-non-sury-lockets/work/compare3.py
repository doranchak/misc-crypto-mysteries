import sys, subprocess, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from leaflocker_grids import GRIDS
CL = {'Balloch':'014r3ru3','Blarney':'92y4ru99','Caerphilly':'62s47y74'}
def enc(t,opt=''):
    out = subprocess.run(['node',__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'bwip_enc.js'),t,opt],capture_output=True,text=True)
    return np.array([list(map(int,l)) for l in out.stdout.split('\n')[1:] if l.strip()])
for k in CL:
    g=np.array(GRIDS[k]); best=[]
    for m in range(4):
        e=enc(CL[k],'mask=%d'%m)
        for r in range(4):
            for f in (0,1):
                v=np.rot90(g,r); v=np.fliplr(v) if f else v
                if v.shape==e.shape: best.append((int((v!=e).sum()),m,r*90,f))
                # also try transposed shapes against 14x21? only same shape
    best.sort(); print(k,best[:4])
