import cv2,numpy as np,sys,subprocess
# coltile.py img out xtop xbot scale hw y0,y1 ...
img,out,xt,xb,s,hw=sys.argv[1:7]; ims=[]
for k,r in enumerate(sys.argv[7:]):
    y0,y1=r.split(',')
    p='/tmp/claude-501/s/017523853334/scratchpad/img/_c%d.jpg'%k
    subprocess.run(['/opt/homebrew/bin/python3.11','-I','scripts/colx.py',img,p,xt,xb,y0,y1,s,hw],check=True)
    ims.append(cv2.imread(p,0))
h=max(i.shape[0] for i in ims)
o=np.full((h,sum(i.shape[1]+24 for i in ims)),255,np.uint8);x=0
for i in ims: o[:i.shape[0],x:x+i.shape[1]]=i; o[:,x+i.shape[1]:x+i.shape[1]+24]=170; x+=i.shape[1]+24
cv2.imwrite(out,o);print(o.shape)
