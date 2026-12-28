# Render the recovered tail of the earlier 1000-px-wide RGBA PNG (rows aligned from the end of the stream)
import pickle, sys, numpy as np
from collections import Counter
from PIL import Image
res=pickle.load(open(sys.argv[1],'rb')); out=sys.argv[2]
W=1000; bpp=4; stride=1+W*bpp
nrows=len(res)//stride
data=res[len(res)-nrows*stride:]
img=np.zeros((nrows,W*bpp),dtype=np.int32)
prev=np.zeros(W*bpp,dtype=np.int32)
ft=Counter()
for r in range(nrows):
    row=np.array(data[r*stride:(r+1)*stride],dtype=np.int32)
    f=row[0]; raw=row[1:]; ft[int(f)]+=1
    cur=np.zeros(W*bpp,dtype=np.int32)
    if f==0 or f<0:
        cur=raw.copy()
    elif f==2:
        cur=np.where((raw<0)|(prev<0),-1,(raw+prev)%256)
    else:
        for i in range(W*bpp):
            x=raw[i]
            a=cur[i-bpp] if i>=bpp else 0
            b=prev[i]; c=prev[i-bpp] if i>=bpp else 0
            if x<0 or a<0 or (f>=3 and (b<0 or (f==4 and c<0))): cur[i]=-1; continue
            if f==1: cur[i]=(x+a)%256
            elif f==3: cur[i]=(x+((a+b)>>1))%256
            elif f==4:
                p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
                pr=a if (pa<=pb and pa<=pc) else (b if pb<=pc else c)
                cur[i]=(x+pr)%256
            else: cur[i]=-1
    img[r]=cur; prev=cur
print('rows',nrows,'filters',ft)
rgba=img.reshape(nrows,W,4)
unk=(rgba<0).any(2)
rgb=np.clip(rgba[:,:,:3],0,255).astype(np.uint8)
rgb[unk]=(255,0,255)
Image.fromarray(rgb).save(out)
print('unknown px',unk.sum(), 'alpha values',Counter(rgba[:,:,3][~unk].ravel().tolist()).most_common(4))
