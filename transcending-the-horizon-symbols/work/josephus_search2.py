import numpy as np, re, sys
sys.path.insert(0,'work')
Q=np.load('work/quad_en.npy')
from josephus_search import jos, undo
def bsc(t):
    ws=[re.sub('[^A-Z]','',w.upper()) for w in t.split()]
    tot=0;n=0
    for a,b in zip(ws,ws[1:]):
        s=(a[-3:]+b[:3])
        if len(s)<4: continue
        x=np.array([ord(c)-65 for c in s]); tot+=Q[x[:-3]*17576+x[1:-2]*676+x[2:-1]*26+x[3:]].sum(); n+=len(s)-3
    return tot/n
for k_ in (2,3,4):
    words=open(f'results/joint_para{k_}.txt').read().split()
    res=[(bsc(' '.join(words)),0,0,0)]
    for s in range(1,8):
        for k in range(2,10):
            for d in (0,1,2):
                t=undo(words,s,k,d); res.append((bsc(t),s,k,d))
    print('para',k_,'identity',round(res[0][0],3))
    res.sort(reverse=True)
    print('  ', [(round(float(a),3),s,k,d) for a,s,k,d in res[:6]])
