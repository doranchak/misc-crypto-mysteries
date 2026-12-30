import cv2, numpy as np, sys, json
S=sys.argv[1]; trans=sys.argv[2]; want=sys.argv[3]
gaps=json.load(open('gaps.json'))
out=[]
for ln in open(trans):
    p=ln.split()
    if len(p)<3: continue
    tag,l=p[0],int(p[1]); stem=gaps['%s %d'%(tag,l)]['stem']
    im=cv2.imread('%s/%s_L%02d.png'%(S,tag,l)); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(int); bg=np.median(g)
    dark=g<bg-45
    for i,q in enumerate(p[2:]):
        a,x=q.rsplit('@',1); x=int(x)
        if a!=want: continue
        # find the column near x with the longest vertical dark run through or near stem
        best=None
        for xx in range(x-15,x+16):
            col=dark[:,xx-1:xx+2].any(1)
            # extend up from stem
            up=0
            y=stem-6
            while y>0 and col[y]: y-=1
            top=stem-y if col[stem-6] else 0
            y=stem+6
            while y<len(col)-1 and col[y]: y+=1
            bot=y-stem if col[stem+6] else 0
            if best is None or top+bot>best[0]+best[1]: best=(top,bot,xx)
        out.append((tag,l,i,x,best[0],best[1]))
        print('%s L%d #%d x=%d up=%d down=%d'%(tag,l,i,x,best[0],best[1]))
