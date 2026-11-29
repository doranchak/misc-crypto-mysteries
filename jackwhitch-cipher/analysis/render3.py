import cv2, numpy as np, json, sys
from stroke_fit import SLOT, NAMES
clean = cv2.imread('clean.png',0)
def render(fitfile, r, g0, g1, scale=1.3, out=None):
    fit=json.load(open(fitfile))
    gl = fit[str(r)][g0:g1]
    x0 = int(min(g['C'] for g in gl)-85); x1=int(max(g['C'] for g in gl)+85)
    y0 = int(min(g['y2'] for g in gl)-135); y1=int(max(g['y2'] for g in gl)+135)
    x0=max(0,x0); y0=max(0,y0)
    a = cv2.cvtColor(clean[y0:y1, x0:x1], cv2.COLOR_GRAY2BGR)
    a = (a*0.5).astype(np.uint8)
    a = cv2.resize(a,None,fx=scale,fy=scale,interpolation=cv2.INTER_LINEAR)
    for gi,g in enumerate(gl):
        C=(g['C']-x0)*scale; y2=(g['y2']-y0)*scale; uy=g['uy']*scale; xo=g.get('xo',48)*scale
        for nm,((xa,la),(xb,lb)) in SLOT.items():
            if nm in g['on']:
                col=(0,0,255) if nm[0]=='U' else (255,170,0)
                A=(int(C+xa*xo),int(y2+(la-2)*uy)); B=(int(C+xb*xo),int(y2+(lb-2)*uy))
                cv2.line(a,A,B,col,2)
        cv2.putText(a,str(g0+gi+1),(int(C)-10,int(y2-2*uy)-14),cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,255,255),2)
        cv2.line(a,(int(C),int(y2-2*uy)-8),(int(C),int(y2-2*uy)),(0,255,255),1)
    for x in range((x0//50+1)*50, x1, 50):
        X=int((x-x0)*scale); cv2.line(a,(X,0),(X,8),(255,255,255),1)
        cv2.putText(a,str(x),(X-12,20),cv2.FONT_HERSHEY_SIMPLEX,0.35,(255,255,255),1)
    out=out or f'f3_r{r}_{g0+1}_{g1}.png'
    cv2.imwrite(out,a); print(out,a.shape)
if __name__=='__main__':
    render(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]), float(sys.argv[5]) if len(sys.argv)>5 else 1.3)
