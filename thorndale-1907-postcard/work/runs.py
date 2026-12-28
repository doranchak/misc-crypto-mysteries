import json, numpy as np, cv2
from PIL import Image
im = np.asarray(Image.open('img/rotated180.jpg').convert('RGB')).astype(np.int16)
g = im.mean(2)
bg = cv2.GaussianBlur(g.astype(np.float32), (0,0), 25)
pencil = ((bg-g) > 30).astype(np.uint8)
dark = cv2.dilate((g < 55).astype(np.uint8), np.ones((9,9),np.uint8))
pencil[dark>0] = 0
pencil = cv2.morphologyEx(pencil, cv2.MORPH_OPEN, np.ones((3,3),np.uint8))
n, lab, st, cen = cv2.connectedComponentsWithStats(pencil, 8)
keep = np.zeros(n, bool); keep[1:] = st[1:,4] >= 40
mask = keep[lab]
bands = {1:(1050,1235,0,3024),2:(1300,1495,0,3024),3:(1515,1705,0,3024),4:(1750,1965,0,3024),
 5:(1985,2165,0,3024),6:(2250,2445,0,3024),7:(2480,2665,0,3024),8:(2710,2865,0,3024),
 9:(2950,3140,0,3024),10:(3215,3370,0,2400),11:(3370,3480,2200,2700)}
out = {}
for L,(y0,y1,x0,x1) in bands.items():
    sub = mask[y0:y1, x0:x1]
    col = sub.sum(0) > 2
    runs=[]; i=0; W=len(col)
    while i < W:
        if col[i]:
            j=i
            while j < W and col[j]: j+=1
            runs.append([i+x0, j+x0]); i=j
        else: i+=1
    # merge runs with gap < 14
    m=[]
    for r in runs:
        if m and r[0]-m[-1][1] < 14: m[-1][1]=r[1]
        else: m.append(r)
    m=[r for r in m if r[1]-r[0] >= 8]
    # vertical extent per run
    res=[]
    for a,b in m:
        rows = np.where(mask[y0:y1, a:b].any(1))[0]
        res.append([a, int(y0+rows.min()), b, int(y0+rows.max())])
    out[L]=res
    print(L, len(res), ' '.join(f'{a}-{b}' for a,_,b,_ in res))
json.dump(out, open('results/runs.json','w'))
