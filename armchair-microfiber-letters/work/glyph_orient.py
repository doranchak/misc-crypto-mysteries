# Per-glyph stroke-direction census: dark DoG pixels classified by local orientation.
import sys, cv2, numpy as np, json
src, boxes_f, out = sys.argv[1], sys.argv[2], sys.argv[3]
im=cv2.imread(src); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)
d=cv2.GaussianBlur(g,(0,0),2.2)-cv2.GaussianBlur(g,(0,0),14)
gs=cv2.GaussianBlur(g,(0,0),3)
gx=cv2.Sobel(gs,cv2.CV_32F,1,0); gy=cv2.Sobel(gs,cv2.CV_32F,0,1)
Jxx=cv2.GaussianBlur(gx*gx,(0,0),5); Jyy=cv2.GaussianBlur(gy*gy,(0,0),5); Jxy=cv2.GaussianBlur(gx*gy,(0,0),5)
theta=0.5*np.arctan2(2*Jxy,Jxx-Jyy)
ang=(-(np.degrees(theta)+90))%180   # stroke direction, degrees from horizontal, counter-clockwise, y up
thr=np.percentile(d,4)               # darkest 4% of the whole photo = "mark" pixels
mask=d<thr
def census(x0,y0,x1,y1):
    a=ang[y0:y1,x0:x1][mask[y0:y1,x0:x1]]
    n=len(a)
    fw=np.mean((a>=50)&(a<100)) if n else 0      # '/' steep forward slant (like the dominant streaks)
    bk=np.mean((a>=100)&(a<160)) if n else 0     # '\' back slant (needed for the right leg of a Λ, A, M, N...)
    fl=np.mean((a<30)|(a>=160)) if n else 0      # near-horizontal
    return dict(n=int(n),forward=round(float(fw),3),back=round(float(bk),3),flat=round(float(fl),3),other=round(float(1-fw-bk-fl),3))
res={'threshold':float(thr),'glyphs':{},'regions':{}}
for b in json.load(open(boxes_f)):
    res['glyphs'][b['id']]=census(*b['box'])
res['regions']['text band 520-1120 x 60-300']=census(520,60,1120,300)
res['regions']['whole photo']=census(0,0,g.shape[1],g.shape[0])
res['regions']['area below/left of the text 250-700 x 230-400']=census(250,230,700,400)
# dominant direction histogram for the text band
a=ang[60:300,520:1120][mask[60:300,520:1120]]
h,_=np.histogram(a,bins=18,range=(0,180)); res['text_band_hist_10deg']=h.tolist()
json.dump(res,open(out,'w'),indent=1)
for k,v in res['glyphs'].items(): print(k,v)
for k,v in res['regions'].items(): print(k,v)
print(res['text_band_hist_10deg'])
