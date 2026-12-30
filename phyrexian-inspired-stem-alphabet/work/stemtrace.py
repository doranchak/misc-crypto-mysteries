import cv2, numpy as np, sys
S=sys.argv[1]; tag=sys.argv[2]; l=int(sys.argv[3])
im=cv2.imread('%s/%s_L%02d.png'%(S,tag,l))
g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(float)
H,W=g.shape; c=H//2
bg=np.median(g)
band=g[c-25:c+25]
d=np.clip(bg-band-20,0,None)  # darkness
# per column: centroid and thickness of dark run nearest center
ys=[];th=[]
for x in range(W):
    col=d[:,x]
    if col.sum()<30: ys.append(np.nan); th.append(0); continue
    rows=np.where(col>15)[0]
    if len(rows)==0 or len(rows)>14: ys.append(np.nan); th.append(len(rows)); continue  # vertical stroke crossing
    ys.append((rows*col[rows]).sum()/col[rows].sum()+c-25); th.append(len(rows))
ys=np.array(ys); th=np.array(th)
# plot
P=np.full((200,W,3),255,np.uint8)
P[:100]=cv2.resize(im[c-25:c+25],(W,100))
for x in range(W):
    if not np.isnan(ys[x]):
        y=int(100+ (ys[x]-(c-25))*2); cv2.circle(P,(x,min(199,max(100,y))),1,(0,0,255),-1)
    if th[x]>0: cv2.line(P,(x,199),(x,199-min(30,th[x]*2)),(200,150,0),1)
for x in range(0,W,100): cv2.putText(P,str(x),(x,112),cv2.FONT_HERSHEY_SIMPLEX,0.35,(0,120,0),1)
cv2.imwrite('%s/trace_%s_%d.png'%(S,tag,l),P)
np.save('%s/trace_%s_%d.npy'%(S,tag,l),np.vstack([ys,th]))
