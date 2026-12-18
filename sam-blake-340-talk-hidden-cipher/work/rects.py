import sys; sys.path.insert(0,'/private/tmp/claude-501/s/845569979731/scratchpad/work')
exec(open('sections.py').read().split('out=[]')[0])
from multiprocessing import Pool
from functools import lru_cache
PC={}
def getP(H,W):
    if (H,W) not in PC: PC[(H,W)]=perms_for(H,W)
    return PC[(H,W)]
def job(r0):
    res=[]
    for r1 in range(r0+1,12):
        for c0 in range(26):
            for c1 in range(c0+1,27):
                H,W=r1-r0,c1-c0
                if H*W<90 or (H==11 and W==26): continue
                sub=G[r0:r1,c0:c1]; t=to_int(sub.ravel()); P,names=getP(H,W)
                sc=scores(t[P]); j=int(np.argmax(sc))
                res.append((float(sc[j]),r0,r1,c0,c1,names[j],''.join(sub.ravel()[P[j]])[:50]))
    return res
if __name__=='__main__':
    allr=[]
    with Pool(11) as p:
        for r in p.imap_unordered(job,range(11)): allr+=r
    allr.sort(reverse=True)
    for o in allr[:20]: print(round(o[0],3),o[1:])
