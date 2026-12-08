import numpy as np, pickle, collections, sys
sys.argv=['x']
exec(open('work/repair.py').read().split('# step 1')[0])
groups=[list(g) for g in pickle.load(open('work/groups3.pkl','rb'))['groups'].values()]
R,ass=cluster(groups); cnt=collections.Counter(ass)
goodR=[R[k] for k in cnt if cnt[k]>=4]
def splits(g,axis):
    # split CC list by projection gaps along axis (0=y,1=x)
    k0,k1=('y0','y1') if axis==0 else ('x0','x1')
    L=sorted(g,key=lambda i:ccs[i][k0]); parts=[[L[0]]]; mx=ccs[L[0]][k1]
    for i in L[1:]:
        if ccs[i][k0]>mx+5: parts.append([i])
        else: parts[-1].append(i)
        mx=max(mx,ccs[i][k1])
    return parts
def try_split(g):
    # recursive: if g matches good type, keep; else try splitting y then x
    if match(mask(g),goodR) is not None: return [g]
    for ax in (0,1):
        parts=splits(g,ax)
        if len(parts)>1:
            out=[]
            ok=True
            for p in parts:
                sub=try_split(p)
                if sub is None: ok=False;break
                out+=sub
            if ok: return out
    return None
new=[];nsplit=0
for gi,g in enumerate(groups):
    if cnt[ass[gi]]<=2:
        s=try_split(g)
        if s and len(s)>1: new+=s;nsplit+=1;continue
    new.append(g)
print('split',nsplit,'groups',len(new))
pickle.dump(dict(groups={i:g for i,g in enumerate(new)}),open('work/groups4.pkl','wb'))
