import sys; sys.path.insert(0,'.')
from common import *
def exhaustive(s, m, W, top=5):
    seg=A[s:s+W]
    # quadgram j uses key indices (j..j+3)%m ; build score array over key space via chunks on key[0]
    nq=W-3
    best=[]
    # precompute per j a 26^4 table over (k_{j%m},k_{(j+1)%m},k_{(j+2)%m},k_{(j+3)%m})
    g=np.arange(26)
    tabs=[]
    for j in range(nq):
        c=seg[j:j+4]
        a0=(c[0]-g)%26; a1=(c[1]-g)%26; a2=(c[2]-g)%26; a3=(c[3]-g)%26
        idx=((a0[:,None,None,None]*26+a1[None,:,None,None])*26+a2[None,None,:,None])*26+a3[None,None,None,:]
        tabs.append(Q[idx].astype(np.float32))
    for k0 in range(26):
        tot=np.zeros((26,)*(m-1),dtype=np.float32)
        for j in range(nq):
            ids=[(j+t)%m for t in range(4)]
            T=tabs[j]
            # fix k0 where index 0 appears
            # build einsum-like broadcast: dims for key indices 1..m-1
            sl=[]
            sub=T
            # if any id==0, take slice
            order=[]
            for t,i in enumerate(ids):
                order.append(i)
            # handle via np.take for index 0
            arr=T
            dims=[]
            for t,i in enumerate(order):
                dims.append(i)
            # select k0 for dims==0
            for t in reversed(range(4)):
                if dims[t]==0:
                    arr=np.take(arr,k0,axis=t); dims.pop(t)
            # now arr has axes for dims (key indices >=1), possibly repeated (if m<4)
            # reduce repeated dims via diagonal
            while len(set(dims))<len(dims):
                for a in range(len(dims)):
                    for b in range(a+1,len(dims)):
                        if dims[a]==dims[b]:
                            arr=np.diagonal(arr,axis1=a,axis2=b)
                            d=dims[a]; dims=[x for t2,x in enumerate(dims) if t2 not in (a,b)]+[d]
                            break
                    else: continue
                    break
            shape=[1]*(m-1)
            # transpose arr axes into order of dims sorted
            perm=np.argsort(dims); arr=np.transpose(arr,perm); ds=sorted(dims)
            for d in ds: shape[d-1]=26
            tot+=arr.reshape(shape)
        tot/=nq
        flat=tot.ravel()
        ii=np.argpartition(-flat,top)[:top]
        for i in ii:
            rest=np.unravel_index(i,tot.shape)
            best.append((float(flat[i]),''.join(chr(x+65) for x in (k0,)+tuple(rest))))
    best.sort(reverse=True)
    return best[:top]
if __name__=='__main__':
    for s in [int(x) for x in sys.argv[1].split(',')]:
        for m in range(3,7):
            b=exhaustive(s,m,int(sys.argv[2]))
            print(s,m,[(round(a,3),k) for a,k in b[:3]])
