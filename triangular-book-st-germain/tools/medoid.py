# pick typical exemplars per letter: medoid of normalized ink images, then nearest neighbours
import sys, json, numpy as np
from PIL import Image, ImageFilter
G=json.load(open(sys.argv[1])); fulldir=sys.argv[2]; out=sys.argv[3]; K=int(sys.argv[4])
cache={}
def img(scan):
    if scan not in cache: cache[scan]=Image.open(f'{fulldir}/{scan}.jpg').convert('RGB')
    return cache[scan]
def feat(e):
    x0,y0,x1,y1=e['box']; c=img(e['scan']).crop((x0,y0,x1,y1))
    a=np.asarray(c).astype(int); hsv=np.asarray(c.convert('HSV')).astype(int)
    m=((a.max(2)<150)|((hsv[...,1]>70)&(a.max(2)<210))).astype(np.uint8)*255
    h,w=m.shape; S=max(h,w); sq=np.zeros((S,S),np.uint8); sq[(S-h)//2:(S-h)//2+h,(S-w)//2:(S-w)//2+w]=m
    im=Image.fromarray(sq).resize((32,32),Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.2))
    return np.asarray(im).astype(float).ravel()/255, w/h
res={}
for k,v in G.items():
    if len(v)<3: res[k]=v; continue
    F=[feat(e) for e in v]; X=np.array([f[0] for f in F]); ar=np.array([f[1] for f in F])
    D=((X[:,None,:]-X[None,:,:])**2).sum(-1)+ 40*(np.log(ar[:,None])-np.log(ar[None,:]))**2
    # robust medoid: minimise sum of the 60% smallest distances
    q=max(2,int(0.6*len(v)))
    score=np.sort(D,1)[:,:q].sum(1); med=int(score.argmin())
    order=np.argsort(D[med])
    res[k]=[dict(v[i],dist=float(D[med,i])) for i in order[:K]]
json.dump(res,open(out,'w'))
print({k:len(v) for k,v in res.items()})
