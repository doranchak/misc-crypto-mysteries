import sys, subprocess, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from leaflocker_grids import GRIDS
CL = {'Balloch':'014r3ru3','Blarney':'92y4ru99','Bolton':'8u3s3y11','Bootham':'6rs527r5','Brasenose':'5ru51u68','Caerphilly':'62s47y74'}
def enc(t,opt=''):
    out = subprocess.run(['node',__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'bwip_enc.js'),t,opt],capture_output=True,text=True)
    lines=out.stdout.split('\n')[1:]
    return np.array([list(map(int,l)) for l in lines if l.strip()])
for k,g in GRIDS.items():
    g=np.array(g); res=[]
    for m in range(0,8):
        e=enc(CL[k],'mask=%d'%m)
        if e.shape!=g.shape: res.append((m,'shape',e.shape)); continue
        d=int((g!=e).sum()); res.append((m,d))
    print(k,CL[k],res)
