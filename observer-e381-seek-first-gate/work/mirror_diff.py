# "Butterfly" = mirror symmetry: find the best vertical mirror axis and show left/right differences.
# Usage: python3.11 mirror_diff.py image.png out_prefix
import sys, numpy as np
from PIL import Image
im=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(int)
H,W,_=im.shape; g=im.sum(2)
best=None
for c2 in range(W-200,W+201):          # axis at c2/2 (half-pixel steps)
    half=min(c2//2, W-1-(c2-c2//2))-1
    if half<200: continue
    L=g[:, c2//2-half:c2//2][:, ::-1]; R=g[:, c2-c2//2:c2-c2//2+half]
    if L.shape!=R.shape: continue
    e=np.mean(np.abs(L-R))
    if best is None or e<best[0]: best=(e,c2,half)
e,c2,half=best
print('best axis x=%.1f mean|L-R|=%.2f (sum of RGB)'%(c2/2,e))
L=im[:, c2//2-half:c2//2][:, ::-1]; R=im[:, c2-c2//2:c2-c2//2+half]
d=np.abs(L-R).sum(2)
print('diff>0 fraction %.3f, diff>60 fraction %.3f'%(np.mean(d>0),np.mean(d>60)))
# exact-pixel symmetry of LSB planes
for ch,n in enumerate('RGB'):
    a=(L[...,ch]&1)^(R[...,ch]&1)
    print('LSB xor %s mean %.3f'%(n,a.mean()))
out=np.clip(d*2,0,255).astype(np.uint8)
Image.fromarray(out).save(sys.argv[2]+'_mirror_diff.png')
