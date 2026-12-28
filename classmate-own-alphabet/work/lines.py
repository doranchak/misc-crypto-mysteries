"""Track curved text lines in the binarised photo and write straightened line strips.
usage: lines.py  (writes results/lines/Lnn.png and results/line_paths.json)"""
import cv2, numpy as np, json, os
g=cv2.imread('src/user-supplied/whiteboard_original.jpg',0).astype(np.float32)
bg=cv2.GaussianBlur(cv2.dilate(g,np.ones((15,15),np.uint8)),(0,0),12)
n=np.clip(g/np.maximum(bg,1),0,1)
ink=(n<0.80).astype(np.float32)
ink=cv2.morphologyEx(ink,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
H,W=ink.shape
# seeds: (line name, x_start, y_at_x_start, x_end)
seeds=[('H1',1050,380,1900),('L01',80,670,3350),('L02',250,905,3400),('L03',250,1075,3300),('L04',250,1230,3350),
       ('L05',250,1375,3350),('L06',250,1515,3950),('L07',250,1630,3750),('L08',250,1755,3700),('L09',250,1860,3700),
       ('L10',250,1960,3950),('L11',250,2040,3950),('L12',2050,2080,3450),('H2',400,2260,1700),('L13',350,2470,3800),('L14',350,2640,3300)]
os.makedirs('results/lines',exist_ok=True)
paths={}
step=60; win=120
for name,x0,y0,x1 in seeds:
    xs=list(range(x0,x1,step)); ys=[]; y=y0
    for x in xs:
        sl=ink[max(0,y-60):y+60, x:x+win].sum(1)
        sl=np.convolve(sl,np.ones(31)/31,'same')
        if sl.max()>2:
            dy=int(np.argmax(sl))-60 if max(0,y-60)==y-60 else 0
            # weighted centre near the peak to avoid jumping lines
            idx=np.arange(len(sl)); w=sl*(np.abs(idx-60)<45)
            if w.sum()>0: dy=int((idx*w).sum()/w.sum())-60
            y=int(y+0.5*dy)
        ys.append(y)
    ys=np.array(ys,float); k=5
    ys=np.convolve(np.pad(ys,(k//2,k//2),'edge'),np.ones(k)/k,'valid')
    paths[name]=[(int(a),int(b)) for a,b in zip(xs,ys)]
    # straightened strip
    hh=95
    cols=[]
    for x in range(x0,x1):
        yc=int(np.interp(x,xs,ys))
        cols.append(n[max(0,yc-hh):yc+hh, x] if yc-hh>=0 else np.ones(2*hh))
    strip=np.stack([c if len(c)==2*hh else np.pad(c,(0,2*hh-len(c)),constant_values=1) for c in cols],1)
    lo,hi=np.percentile(strip,1),np.percentile(strip,60)
    strip=(np.clip((strip-lo)/(hi-lo+1e-6),0,1)*255).astype(np.uint8)
    cv2.imwrite(f'results/lines/{name}.png',strip)
json.dump(paths,open('results/line_paths.json','w'))
print({k:(v[0][1],v[-1][1]) for k,v in paths.items()})
