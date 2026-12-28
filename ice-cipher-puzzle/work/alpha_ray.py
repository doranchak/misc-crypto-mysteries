import sys,json,numpy as np,cv2
im=cv2.imread(sys.argv[1]).astype(np.float32); G=json.load(open(sys.argv[2])); L=float(sys.argv[3])
u=np.array([0,L]); v=np.array([L*np.sqrt(3)/2,-L/2])
dirs=[-u,v,v+u,u,-v,-v-u]
def alpha(p,d):
    n=np.array([-d[1],d[0]])/np.linalg.norm(d)
    A=[]
    for t in np.linspace(0.2,0.8,13):
        q=p+t*d
        if not (31<q[0]<823 and 31<q[1]<823): return None
        c=im[int(round(q[1])),int(round(q[0]))]
        s=(im[int(round(q[1]+6*n[1])),int(round(q[0]+6*n[0]))]+im[int(round(q[1]-6*n[1])),int(round(q[0]-6*n[0]))])/2
        A.append(np.median((c-s)/np.maximum(255-s,15)))
    return float(np.median(A))
for g in G:
    p=np.array([g['x'],g['y']]); g['alpha']=[alpha(p,d) for d in dirs]
json.dump(G,open(sys.argv[2],'w'))
pres=[a for g in G for a,v in zip(g['alpha'],g['vals']) if a is not None and v is not None and v>30]
ab=[a for g in G for a,v in zip(g['alpha'],g['vals']) if a is not None and v is not None and v<=30]
print('alpha present min/5%%: %.2f %.2f  absent max/95%%: %.2f %.2f'%(min(pres),np.percentile(pres,5),max(ab),np.percentile(ab,95)))
for g in G:
    for k,(a,v) in enumerate(zip(g['alpha'],g['vals'])):
        if v is not None and 15<v<45: print('ambig',round(g['x']),round(g['y']),k,'ridge',round(v,1),'alpha',None if a is None else round(a,2))
