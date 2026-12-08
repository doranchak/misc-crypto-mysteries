import numpy as np,json,sys,cv2
S=sys.argv[1]
left={1:90,2:150,3:205,4:270,5:322,6:385,7:450,8:522,9:585,10:650,11:730,12:825,13:910}
pts={1:[(624,94),(1287,122),(1652,119),(1938,109),(2220,97)],
2:[(729,164),(2030,175)],
3:[(632,220),(1109,246),(1959,242)],
4:[(441,273),(936,300),(1419,308),(2267,291)],
5:[(447,335),(1037,377),(1312,383),(1893,369),(2187,360)],
6:[(648,416),(1234,443),(2009,434)],
7:[(947,505),(1240,511),(1819,500),(2449,477)],
8:[(341,540),(1142,578),(1740,568),(2456,550)],
9:[(749,636),(1335,648),(1658,638),(2057,633)],
10:[(857,715),(2089,704)],
11:[(861,790),(1167,796),(1479,796),(1880,781)],
12:[(355,840),(650,851),(1898,850),(2326,847)],
13:[(772,934),(1184,942),(1390,942),(1924,930)]}
# add mid anchors for sparse rows from neighbour average
def ycurve(k):
    a=[(80,left[k])]+pts[k]
    a.sort(); return np.array([p[0] for p in a]),np.array([p[1] for p in a],float)
curves={k:ycurve(k) for k in pts}
def yc(k,x):
    xs,ys=curves[k]; return np.interp(x,xs,ys)
# refine sparse rows using neighbours' shape
for k in [2,10]:
    xs=np.arange(80,2500,50)
    nb=[(yc(k-1,x)+yc(k+1,x))/2 for x in xs]
    # offset neighbours-average to pass through own anchors
    own=curves[k]; off=np.interp(xs,own[0],own[1]-np.interp(own[0],xs,nb))
    curves[k]=(xs,np.array(nb)+off)
json.dump({k:[list(map(float,curves[k][0])),list(map(float,curves[k][1]))] for k in curves},open(S+'/work/rowcurves.json','w'))
r=cv2.imread(S+'/work/rect.png')
H,W=r.shape[:2]; h=44
X=np.arange(W)
strips=[]
for k in range(1,14):
    cy=yc(k,X).astype(np.float32)
    mapx=np.tile(X.astype(np.float32),(2*h,1)); mapy=cy[None,:]+np.arange(-h,h,dtype=np.float32)[:,None]
    st=cv2.remap(r,mapx,mapy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    cv2.imwrite(S+f'/work/row{k:02d}.png',st); strips.append(st)
cv2.imwrite(S+'/work/rows_all.png',cv2.resize(np.vstack(strips),None,fx=0.6,fy=0.6))
