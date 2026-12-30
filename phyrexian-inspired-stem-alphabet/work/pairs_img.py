import cv2, numpy as np, sys, json
S=sys.argv[1]; trans=sys.argv[2]; pairs=[tuple(x.split(',')) for x in sys.argv[4].split(';')]; out=sys.argv[3]
gaps=json.load(open('gaps.json'))
tiles=[]
for ln in open(trans):
    p=ln.split()
    if len(p)<3: continue
    tag,l=p[0],int(p[1]); stem=gaps['%s %d'%(tag,l)]['stem']
    im=cv2.imread('%s/%s_L%02d.png'%(S,tag,l))
    t=[(a,int(x)) for a,x in (q.rsplit('@',1) for q in p[2:])]
    for i in range(len(t)-1):
        if (t[i][0],t[i+1][0]) in pairs:
            xa,xb=t[i][1],t[i+1][1]; xm=(xa+xb)//2
            c=im[stem-60:stem+60, max(0,xm-70):xm+70].copy()
            if c.shape[1]<140: c=np.hstack([c,np.full((120,140-c.shape[1],3),255,np.uint8)])
            c=cv2.resize(c,None,fx=1.3,fy=1.3)
            cv2.putText(c,'%s%d.%d %s%s d=%d'%(tag[1],l,i,t[i][0],t[i+1][0],xb-xa),(2,12),cv2.FONT_HERSHEY_SIMPLEX,0.38,(0,0,255),1)
            tiles.append(c)
per=8; rows=[]
for k in range(0,len(tiles),per):
    r=tiles[k:k+per]
    while len(r)<per: r.append(np.full_like(tiles[0],255))
    rows.append(np.hstack([np.pad(x,((2,2),(2,2),(0,0)),constant_values=255) for x in r]))
cv2.imwrite(out,np.vstack(rows)); print(len(tiles))
