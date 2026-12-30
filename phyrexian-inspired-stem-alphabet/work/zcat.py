import cv2, numpy as np, sys, json
S=sys.argv[1]; trans=sys.argv[2]; want=sys.argv[3].split(','); out=sys.argv[4]
y0,y1=int(sys.argv[5]),int(sys.argv[6]); xl,xr=int(sys.argv[7]),int(sys.argv[8]); sc=float(sys.argv[9]); per=int(sys.argv[10])
gaps=json.load(open('gaps.json'))
tiles=[]
for ln in open(trans):
    p=ln.split()
    if len(p)<3: continue
    tag,l=p[0],int(p[1]); stem=gaps['%s %d'%(tag,l)]['stem']
    im=cv2.imread('%s/%s_L%02d.png'%(S,tag,l))
    for i,q in enumerate(p[2:]):
        a,x=q.rsplit('@',1); x=int(x)
        if a not in want: continue
        t=im[max(0,stem+y0):stem+y1, max(0,x+xl):x+xr].copy()
        t=cv2.resize(t,(int((xr-xl)*sc),int((y1-y0)*sc)))
        cv2.putText(t,'%s%d.%d'%(tag[1],l,i),(2,12),cv2.FONT_HERSHEY_SIMPLEX,0.4,(0,0,255),1)
        tiles.append(t)
rows=[]
for k in range(0,len(tiles),per):
    r=tiles[k:k+per]
    while len(r)<per: r.append(np.full_like(tiles[0],255))
    rows.append(np.hstack([np.pad(t,((2,2),(2,2),(0,0)),constant_values=255) for t in r]))
cv2.imwrite(out,np.vstack(rows))
print(len(tiles))
