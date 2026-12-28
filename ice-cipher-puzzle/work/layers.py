import sys,json,numpy as np,collections,cv2
S=json.load(open(sys.argv[1])); x0,y0,h=map(float,sys.argv[2:5]); tag=sys.argv[5]; Y0=int(sys.argv[6]) if len(sys.argv)>6 else 4
a=2*h/np.sqrt(3)
dirs={90:np.array([0,1.0]),30:np.array([np.sqrt(3)/2,-0.5]),150:np.array([np.sqrt(3)/2,0.5])}
bases={}
for th,d in dirs.items():
    n=np.array([-d[1],d[0]]); lines=collections.defaultdict(list)
    for k in range(-30,60):
        for m in range(-30,60):
            x=x0+k*h; y=y0+m*a+(k%2)*a/2
            lines[round((x*n[0]+y*n[1])/h)].append((x,y))
    for c,pts in lines.items():
        pts.sort(key=lambda p:p[0]*d[0]+p[1]*d[1]); bases[(th,c)]=np.array(pts[0])
def XY(p): return int(round((p[0]-x0)/(h/2))), int(round((p[1]-y0)/(a/4)))
def coset(X,Y):
    b=(Y-Y0)/3; al=(X-b)/2
    return int(round(al-b))%3, (b,al)
L=1.5*a
edges=[]  # (coset, X1,Y1,X2,Y2, th)
bad=0
for s in S:
    b=bases[(s['th'],s['line'])]; d=dirs[s['th']]
    p=b+s['s2']*a*d; q=b+s['e2']*a*d
    # extend clipped ends to frame edge: keep as is but mark
    n=int(round(s['L']/1.5))
    if n<1: continue
    X,Y=XY(p)
    c,(bb,al)=coset(X,Y)
    if abs(bb-round(bb))>0.01 or abs(al-round(al))>0.01: bad+=1; continue
    for t in range(n):
        p1=p+t*L*d; p2=p+(t+1)*L*d
        edges.append(dict(c=c,th=s['th'],p=[float(p1[0]),float(p1[1])],q=[float(p2[0]),float(p2[1])],cl=(s['cs'] and t==0) or (s['ce'] and t==n-1)))
print('bad',bad,'edges',len(edges),collections.Counter(e['c'] for e in edges))
json.dump(edges,open(f'results/layers_{tag}.json','w'))
cols=[(0,0,220),(0,150,0),(220,0,0)]
big=np.full((860,860,3),255,np.uint8)
for ci in range(3):
    img=np.full((860,860,3),255,np.uint8)
    for e in edges:
        if e['c']!=ci: continue
        P=tuple(int(round(v)) for v in e['p']); Q=tuple(int(round(v)) for v in e['q'])
        cv2.line(img,P,Q,(0,0,0),3); cv2.line(big,P,Q,cols[ci],2)
    cv2.rectangle(img,(28,28),(826,826),(180,180,180),1)
    cv2.imwrite(f'results/layer_{tag}_{ci}.png',img)
cv2.imwrite(f'results/layers_{tag}_all.png',big)
