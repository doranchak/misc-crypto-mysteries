import cv2, numpy as np, json, urllib.request
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
# Natural Earth 1:50m countries (public domain); downloaded once into results/
GEO=ROOT+'work/ne_50m_admin_0_countries.geojson'  # cache, not committed
if not os.path.exists(GEO):
    urllib.request.urlretrieve('https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson',GEO)
G=json.load(open(GEO))
def polys(feat):
    g=feat['geometry']
    if g['type']=='Polygon': return [g['coordinates']]
    return g['coordinates']
feats={f['properties']['ADMIN']:f for f in G['features']}
# --- drawn blob, carve the Shannon-like inlet notch
c=np.array(json.load(open(ROOT+'results/blob_contour.json')),float)
R=400
def raster_from_img_contour(c):
    m=np.zeros((1200,800),np.uint8); cv2.fillPoly(m,[c.astype(np.int32)],1)
    cv2.fillPoly(m,[np.array([(545,958),(566,838),(578,848),(574,962)],np.int32)],0)
    ys,xs=np.nonzero(m); pts=np.c_[xs,-ys].astype(float)  # y up
    return pts
B=raster_from_img_contour(c)
def norm(pts):
    mu=pts.mean(0); p=pts-mu; s=np.sqrt(len(p)) # pixel count ~ area
    return p/s, mu, s
def rasterize_pts(p,N=R,ext=1.6):
    m=np.zeros((N,N),np.uint8)
    ij=np.floor((p+ext)/(2*ext)*N).astype(int)
    ok=(ij>=0).all(1)&(ij<N).all(1); ij=ij[ok]
    m[N-1-ij[:,1],ij[:,0]]=1
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    return m
def geo_mask(polylist, lat0):
    # equirectangular w/ cos(lat0) -> fill at high res then sample pixels as points
    allp=[np.array(pl[0]) for pl in polylist]
    xy=[np.c_[p[:,0]*np.cos(np.radians(lat0)),p[:,1]] for p in allp]
    A=np.vstack(xy); lo=A.min(0); hi=A.max(0); sc=1500/max(hi-lo)
    m=np.zeros((int((hi-lo)[1]*sc)+3,int((hi-lo)[0]*sc)+3),np.uint8)
    for p in xy:
        q=((p-lo)*sc); q[:,1]=m.shape[0]-1-q[:,1]
        cv2.fillPoly(m,[q.astype(np.int32)],1)
    ys,xs=np.nonzero(m); pts=np.c_[xs,(m.shape[0]-1-ys)].astype(float)
    return pts, lo, sc, m.shape[0]
def fit(target_pts, src_pts, step=2):
    T,_,_=norm(target_pts); S,_,_=norm(src_pts)
    TM=rasterize_pts(T)
    best=(0,None,None)
    res=[]
    for mir in (0,1):
        S2=S.copy()
        if mir: S2[:,0]*=-1
        for th in range(0,360,step):
            a=np.radians(th); Rm=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
            SM=rasterize_pts(S2@Rm.T)
            iou=(SM&TM).sum()/(SM|TM).sum()
            res.append((mir,th,iou))
            if iou>best[0]: best=(iou,mir,th)
    return best,res
if __name__=='__main__':
    # whole island = Ireland + N. Ireland part of UK
    irl=polys(feats['Ireland']); uk=polys(feats['United Kingdom'])
    ni=[p for p in uk if np.mean(np.array(p[0])[:,0])<-5.4 and 53.9<np.mean(np.array(p[0])[:,1])<55.5]
    big=lambda L:[max(L,key=lambda p:len(p[0]))]
    isl=big(irl)+big(ni)
    I,lo,sc,H=geo_mask(isl,53.5)
    best,res=fit(I,B)
    print('ISLAND best IoU',best)
    for mir in (0,1):
        rr=sorted([r for r in res if r[0]==mir],key=lambda r:-r[2])[:5]; print(' mirror',mir,rr)
    north_up=[r for r in res if r[0]==0 and r[1]==0][0]; print(' north-up unrotated IoU',north_up)
    json.dump([r for r in res],open(ROOT+'results/rot_scan_island.json','w'))
    I2,_,_,_=geo_mask(big(irl),53.5); b2,_=fit(I2,B); print('REPUBLIC best',b2)
    # null: every country's largest polygon
    out=[]
    for name,f in feats.items():
        P=polys(f); P=big(P)
        lat=np.mean(np.array(P[0][0])[:,1])
        if len(P[0][0])<8: continue
        try:
            Q,_,_,_=geo_mask(P,lat); b,_=fit(Q,B,step=4)
        except Exception as e: continue
        out.append((b[0],name,b[1],b[2]))
    out.sort(reverse=True)
    json.dump(out,open(ROOT+'results/country_null.json','w'))
    for i,o in enumerate(out[:25]): print(i+1,o)
    names=[o[1] for o in out]; print('Ireland rank',names.index('Ireland')+1,'of',len(out))
