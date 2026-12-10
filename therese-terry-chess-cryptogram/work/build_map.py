# Build SVG map data (GB + Ireland coastline, places, projected blob/HG) for the report.
import os, json, numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
exec(open(ROOT+'work/fit.py').read().split("if __name__=='__main__':")[0])   # reuse loaders (GEO, feats, polys)
LAT0=53.0; K=np.cos(np.radians(LAT0))
BB=(-10.7,0.9,50.45,55.55)        # lon0,lon1,lat0,lat1 (Ireland + England)
W=520.0; sc=W/((BB[1]-BB[0])*K); H=(BB[3]-BB[2])*sc
def xy(lon,lat): return ((lon-BB[0])*K*sc, (BB[3]-lat)*sc)
def path_of(ring, tol=0.6):
    pts=[xy(*p) for p in ring]
    out=[pts[0]]
    for p in pts[1:]:
        if (p[0]-out[-1][0])**2+(p[1]-out[-1][1])**2>tol*tol: out.append(p)
    if len(out)<4: return ''
    return 'M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in out)+'Z'
paths=[]
for name in ('Ireland','United Kingdom','Isle of Man'):
    if name not in feats: continue
    for poly in polys(feats[name]):
        ring=poly[0]; a=np.array(ring)
        if a[:,0].max()<BB[0] or a[:,0].min()>BB[1] or a[:,1].max()<BB[2] or a[:,1].min()>BB[3]: continue
        if len(ring)<6: continue
        p=path_of(ring)
        if p: paths.append({'c':name,'d':p})
PL={'Seaford':(50.7726,0.1004),'London':(51.5074,-0.1278),'Preston':(53.7632,-2.7031),'Dublin':(53.3498,-6.2603),
    'Cork':(51.8985,-8.4756),'Limerick':(52.6638,-8.6267),'Shannon Airport':(52.7019,-8.9248),'Ennis':(52.8436,-8.9864),
    'Kilrush':(52.6397,-9.4836),'Holyhead':(53.3094,-4.6330),'Dún Laoghaire':(53.2940,-6.1340)}
places={k:dict(zip(('x','y'),[round(v,1) for v in xy(lo,la)]),lat=la,lon=lo) for k,(la,lo) in PL.items()}
# projected drawn blob under two fits (from ctrl.py logic)
blob=np.array(json.load(open(ROOT+'results/blob_contour.json')),float)[::6]
def img(x,y): return complex(x,-y)
def kmc(lat,lon): return complex(lon*K*111.32, lat*111.2)
def inv(z): return (z.imag/111.2, z.real/(K*111.32))
B={'IVtop':(362,395),'IVright':(582,425),'Vleft':(237,488),'Vright':(527,525),'VI':(565,958),'HGtip':(550,1050),'HGtext':(548,1100)}
fits={}
for key,hyp in {'DL':{'IVtop':'Dublin','VI':'Limerick'},'DCL':{'IVtop':'Dublin','Vright':'Cork','VI':'Limerick'}}.items():
    s=np.array([img(*B[k]) for k in hyp]); d=np.array([kmc(*PL[v]) for v in hyp.values()])
    A=np.c_[s,np.ones(len(s))]; (a,b),*_=np.linalg.lstsq(A,d,rcond=None)
    T=lambda x,y:(lambda ll: xy(ll[1],ll[0]))(inv(a*img(x,y)+b))
    fits[key]={'rot':round(float(np.degrees(np.angle(a))),1),'kmpx':round(float(abs(a)),3),
      'outline':'M'+' L'.join('%.1f,%.1f'%T(*p) for p in blob)+'Z',
      'marks':{k:dict(zip(('x','y'),[round(v,1) for v in T(*B[k])]),ll=[round(t,3) for t in inv(a*img(*B[k])+b)]) for k in B}}
json.dump({'W':W,'H':round(H,1),'paths':paths,'places':places,'fits':fits},open(ROOT+'results/map_data.json','w'))
print('paths',len(paths),'W,H',W,round(H,1),'bytes',os.path.getsize(ROOT+'results/map_data.json'))
for k,f in fits.items(): print(k,f['rot'],f['kmpx'],{m:v['ll'] for m,v in f['marks'].items() if m.startswith('HG')})
