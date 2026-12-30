import cv2,numpy as np,sys,subprocess
# tile.py img out col ncols scale y0,y1 y0,y1 ...
img,out,c,n,s=sys.argv[1:6]; rs=sys.argv[6:]
ims=[]
for k,r in enumerate(rs):
    y0,y1=r.split(',')
    subprocess.run(['/opt/homebrew/bin/python3.11','-I','scripts/zc.py',img,'/tmp/claude-501/s/017523853334/scratchpad/img/_t%d.jpg'%k,c,y0,y1,n,s],check=True)
    ims.append(cv2.imread('img/_t%d.jpg'%k,0))
h=max(i.shape[0] for i in ims)
o=np.full((h,sum(i.shape[1]+24 for i in ims)),255,np.uint8);x=0
for i in ims: o[:i.shape[0],x:x+i.shape[1]]=i; o[:, x+i.shape[1]:x+i.shape[1]+24]=180; x+=i.shape[1]+24
cv2.imwrite(out,o);print(o.shape)
