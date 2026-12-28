import sys, json, numpy as np, cv2
path,ej,out=sys.argv[1:4]; thr=float(sys.argv[4]) if len(sys.argv)>4 else 22
im=cv2.imread(path); E=json.load(open(ej))
ov=(im*0.45).astype(np.uint8)
for e in E:
    p=tuple(int(round(c)) for c in e['p']); q=tuple(int(round(c)) for c in e['q'])
    if e['med']>thr: col=(0,0,255)
    elif e['med']>12: col=(0,255,255)
    else: continue
    cv2.line(ov,p,q,col,2)
cv2.imwrite(out,ov)
