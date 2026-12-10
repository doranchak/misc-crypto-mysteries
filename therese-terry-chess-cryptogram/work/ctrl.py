import numpy as np, json
P={'Dublin':(53.3498,-6.2603),'Cork':(51.8985,-8.4756),'Limerick':(52.6638,-8.6267),'Shannon Airport':(52.7019,-8.9248),
   'Ennis':(52.8436,-8.9864),'Kilrush':(52.6397,-9.4836),'Preston':(53.7632,-2.7031),'London':(51.5074,-0.1278),'Seaford':(50.7726,0.1004),
   'Rosslare':(52.2522,-6.3366),'Galway':(53.2707,-9.0568),'Waterford':(52.2593,-7.1101),'Killaloe':(52.8065,-8.4404),'Athlone':(53.4239,-7.9407)}
LAT0=53.0
def km(lat,lon): return np.array([lon*np.cos(np.radians(LAT0))*111.32, lat*111.2])
def inv(x,y): return (y/111.2, x/(np.cos(np.radians(LAT0))*111.32))
def img(x,y): return complex(x,-y)
def sim_fit(src,dst):
    # least-squares complex similarity dst = a*src + b
    s=np.array(src); d=np.array(dst)
    A=np.c_[s,np.ones(len(s))]; sol,*_=np.linalg.lstsq(A,d,rcond=None)
    a,b=sol; res=np.abs(A@sol-d); return a,b,res
def C(name): v=km(*P[name]); return complex(v[0],v[1])
out={}
# GB triangle: I,II,III dots
tri={'I':img(484,317),'II':img(467,293),'III':img(431,249)}
for hyp in [{'I':'Seaford','II':'London','III':'Preston'},{'I':'London','II':'Seaford','III':'Preston'}]:
    a,b,res=sim_fit([tri[k] for k in hyp],[C(v) for v in hyp.values()])
    print('TRI',hyp,'rot %.0f deg, scale %.2f km/px, resid km'%(np.degrees(np.angle(a)),abs(a)),np.round(res,1))
# crossed-out circle: centre ~ island centre (53.4,-8.0)
cir={'centre':img(318,252),'IV':img(352,255),'V':img(305,300)}
a,b,res=sim_fit([cir['IV'],cir['V'],cir['centre']],[C('Dublin'),C('Cork'),complex(*km(53.4,-8.0))])
print('CIRCLE IV=Dublin V=Cork rot %.0f scale %.2f resid'%(np.degrees(np.angle(a)),abs(a)),np.round(res,1))
# big blob
B={'IVtop':img(362,395),'IVright':img(582,425),'Vleft':img(237,488),'Vright':img(527,525),'VI':img(565,958),'HGtip':img(550,1050),'HGtext':img(548,1100)}
rows=[]
for hyp in [{'IVtop':'Dublin','Vright':'Cork','VI':'Limerick'},{'IVtop':'Dublin','Vright':'Cork','VI':'Shannon Airport'},
            {'IVright':'Dublin','Vright':'Cork','VI':'Limerick'},{'IVtop':'Dublin','Vleft':'Cork','VI':'Limerick'},
            {'IVtop':'Dublin','VI':'Limerick'}]:
    a,b,res=sim_fit([B[k] for k in hyp],[C(v) for v in hyp.values()])
    proj={}
    for k in ('HGtip','HGtext','IVright','Vleft','IVtop','Vright','VI'):
        z=a*B[k]+b; proj[k]=tuple(round(t,4) for t in inv(z.real,z.imag))
    print('BLOB',hyp,'rot %.0f deg scale %.2f km/px resid'%(np.degrees(np.angle(a)),abs(a)),np.round(res,1))
    for k,v in proj.items(): print('    ',k,v)
    rows.append({'hyp':hyp,'rot':float(np.degrees(np.angle(a))),'scale':float(abs(a)),'resid':res.tolist(),'proj':proj})
# Limerick-anchored: HG offset from VI using pure 90deg-CW rotation, scale from Dublin->Limerick distance
d_img=abs(B['VI']-B['IVtop']); d_km=abs(C('Limerick')-C('Dublin')); s=d_km/d_img
v=(B['HGtip']-B['VI'])*complex(0,-1)*s  # rotate -90 (drawn up = east)
z=C('Limerick')+v; print('HG tip via Dublin-Limerick scale %.3f km/px, pure east-up:'%s, inv(z.real,z.imag),'offset km',round(v.real,1),round(v.imag,1))
v2=(B['HGtext']-B['VI'])*complex(0,-1)*s; z2=C('Limerick')+v2; print('HG text:',inv(z2.real,z2.imag),'offset km',round(v2.real,1),round(v2.imag,1))
json.dump(rows,open(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/results/ctrl_fits.json','w'),indent=1)
