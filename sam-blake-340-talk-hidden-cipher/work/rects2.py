import sys; sys.path.insert(0,'/private/tmp/claude-501/s/845569979731/scratchpad/work')
exec(open('sections.py').read().split('out=[]')[0])
from multiprocessing import Pool
CTs=''.join(open('/private/tmp/claude-501/s/845569979731/scratchpad/work/ct.txt').read().split())
rows=open('/private/tmp/claude-501/s/845569979731/scratchpad/work/ct.txt').read().split()
CTc=''.join(r[c] for c in range(26) for r in rows)
PC={}
def getP(H,W):
    if (H,W) not in PC: PC[(H,W)]=perms_for(H,W)
    return PC[(H,W)]
def job(args):
    src,W=args
    s=CTs if src=='R' else CTc
    GG=np.array(list(s)).reshape(-1,W); HH=GG.shape[0]
    res=[]
    for r0 in range(HH):
        for r1 in range(r0+1,HH+1):
            for c0 in range(W):
                for c1 in range(c0+1,W+1):
                    H,Wd=r1-r0,c1-c0
                    if H*Wd<100: continue
                    sub=GG[r0:r1,c0:c1]; t=to_int(sub.ravel()); P,names=getP(H,Wd)
                    T=t[P]; sc=np.maximum(scores(T),scores(T[:,::-1])); j=int(np.argmax(sc))
                    res.append((float(sc[j]),src,W,r0,r1,c0,c1,names[j]))
    res.sort(reverse=True)
    return res[:10]
if __name__=='__main__':
    allr=[]
    with Pool(8) as p:
        for r in p.imap_unordered(job,[(s,W) for s in 'RC' for W in (11,13,22,26)]): allr+=r
    allr.sort(reverse=True)
    for o in allr[:15]: print(round(o[0],3),o[1:])
