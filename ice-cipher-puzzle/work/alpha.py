import sys, json, numpy as np, cv2
path,ej,out=sys.argv[1:4]
im=cv2.imread(path).astype(np.float32)
E=json.load(open(ej))
th2n={90:(1,0),30:(0.5,np.sqrt(3)/2),150:(-0.5,np.sqrt(3)/2)}
for e in E:
    (x,y),(qx,qy)=e['p'],e['q']; n=np.array(th2n[e['th']])
    al=[]
    for t in np.linspace(0.25,0.75,9):
        px,py=x+(qx-x)*t,y+(qy-y)*t
        c=im[int(round(py)),int(round(px))]
        s1=im[int(round(py+6*n[1])),int(round(px+6*n[0]))]; s2=im[int(round(py-6*n[1])),int(round(px-6*n[0]))]
        B=(s1+s2)/2
        a=(c-B)/np.maximum(255-B,20)
        al.append(np.median(a))
    e['alpha']=float(np.median(al))
json.dump(E,open(out,'w'))
A=np.array([e['alpha'] for e in E])
h,b=np.histogram(A,bins=40,range=(-0.4,1.2))
print(' '.join(f'{lo:.2f}:{c}' for c,lo in zip(h,b)))
