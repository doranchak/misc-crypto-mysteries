import sys; sys.path.insert(0,'/private/tmp/claude-501/s/845569979731/scratchpad/work')
exec(open('sections.py').read().split('out=[]')[0])
rows=open('/private/tmp/claude-501/s/845569979731/scratchpad/work/ct.txt').read().split()
CTs=''.join(rows)
out=[]
for W in (26,13,22,11):
    GG=np.array(list(CTs)).reshape(-1,W); HH=GG.shape[0]
    for axis in ('r','c'):
        L=HH if axis=='r' else W
        for a0 in range(L):
            for a1 in range(a0+1,L+1):
                sub=GG[a0:a1,:] if axis=='r' else GG[:,a0:a1]
                H,Wd=sub.shape
                if H*Wd<50 or H*Wd==286: continue
                t=to_int(sub.ravel()); P,names=perms_for(H,Wd)
                T=t[P]; sc=np.maximum(scores(T),scores(T[:,::-1])); j=int(np.argmax(sc))
                # z-score against this band's own null (shuffles)
                rng=np.random.default_rng(0)
                null=[float(np.max(np.maximum(scores(rng.permutation(t)[P]),-99))) for _ in range(3)]
                out.append((float(sc[j])-np.mean(null),float(sc[j]),W,axis,a0,a1,H*Wd,names[j],''.join(sub.ravel()[P[j]])[:40]))
out.sort(reverse=True)
for o in out[:15]: print([round(o[0],3),round(o[1],3)]+list(o[2:]))
