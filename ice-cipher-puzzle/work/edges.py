import sys, json, numpy as np, cv2
sys.path.insert(0,'work')
from ridge import load, ridges
path=sys.argv[1]; x0=float(sys.argv[2]); y0=float(sys.argv[3]); h=float(sys.argv[4]); out=sys.argv[5]
I=load(path); R=ridges(I)
a=2*h/np.sqrt(3)
edges=[]
for k in range(-2,40):
    x=x0+k*h
    for m in range(-3,40):
        y=y0+m*a+(k%2)*a/2
        for th,(ex,ey),nb in ((90,(x,y+a),(k,m+1)),(30,(x+h,y-a/2),None),(150,(x+h,y+a/2),None)):
            ts=np.linspace(0.2,0.8,7)
            pts=[(x+(ex-x)*t, y+(ey-y)*t) for t in ts]
            if not all(29<px<825 and 29<py<825 for px,py in pts): continue
            v=[R[th][int(round(py)),int(round(px))] for px,py in pts]
            edges.append(dict(k=k,m=m,th=th,p=(x,y),q=(ex,ey),med=float(np.median(v)),mn=float(np.min(v))))
json.dump(edges,open(out,'w'))
meds=np.array([e['med'] for e in edges])
hist,b=np.histogram(meds,bins=30)
for c,lo in zip(hist,b): print(f'{lo:7.1f} {c}')
print(len(edges))
