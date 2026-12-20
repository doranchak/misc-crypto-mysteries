# Orientation analysis of dark stroke pixels in the armchair photo.
import sys, cv2, numpy as np, json
src=sys.argv[1]; outdir=sys.argv[2]
im=cv2.imread(src); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)
d=cv2.GaussianBlur(g,(0,0),2.2)-cv2.GaussianBlur(g,(0,0),14)
# dark strokes = strongly negative DoG
gx=cv2.Sobel(cv2.GaussianBlur(g,(0,0),3),cv2.CV_32F,1,0); gy=cv2.Sobel(cv2.GaussianBlur(g,(0,0),3),cv2.CV_32F,0,1)
Jxx=cv2.GaussianBlur(gx*gx,(0,0),5); Jyy=cv2.GaussianBlur(gy*gy,(0,0),5); Jxy=cv2.GaussianBlur(gx*gy,(0,0),5)
# dominant gradient angle; stroke direction is perpendicular
theta=0.5*np.arctan2(2*Jxy,Jxx-Jyy)
coh=np.sqrt((Jxx-Jyy)**2+4*Jxy**2)/(Jxx+Jyy+1e-6)
stroke=np.degrees(theta)+90  # stroke direction in image coords (y down)
# convert to math angle (y up), 0..180
ang=(-stroke)%180
res={}
regions={'text band (letters)':(520,60,1120,300),'below text, left (faint)':(250,230,700,400),'whole image':(0,0,1329,420)}
for name,(x0,y0,x1,y1) in regions.items():
    dd=d[y0:y1,x0:x1]; thr=np.percentile(d,4)
    m=(dd<thr)&(coh[y0:y1,x0:x1]>0.4)
    a=ang[y0:y1,x0:x1][m]
    h,_=np.histogram(a,bins=18,range=(0,180))
    res[name]={'n':int(m.sum()),'hist_10deg_bins':h.tolist(),'peak_bin_deg':int(np.argmax(h)*10),
               'frac_within_20deg_of_peak':float(np.mean(np.abs(((a-(np.argmax(h)*10+5))+90)%180-90)<20)) if len(a) else None}
json.dump(res,open(outdir+'/stroke_orientation.json','w'),indent=1)
for k,v in res.items(): print(k,v)
