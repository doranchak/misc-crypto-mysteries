# Extract hex cells from the puzzle PNG via connected components
import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
a=np.array(Image.open('img/c893mesju5he1.png').convert('RGB')).astype(int)
H,W,_=a.shape
green=(abs(a[:,:,0]-32)<20)&(abs(a[:,:,1]-194)<30)&(abs(a[:,:,2]-14)<20)
black=(a.sum(2)<40)
# restrict to inside frame
inside=np.zeros((H,W),bool); inside[36:964,36:964]=True
res=[]
for name,m in [('G',green),('B',black)]:
    lab,n=ndi.label(m&inside)
    sl=ndi.find_objects(lab)
    for i,s in enumerate(sl):
        area=(lab[s]==i+1).sum()
        cy,cx=ndi.center_of_mass(lab==i+1) if area>50 else (0,0)
        if area>50:
            res.append((name,int(area),float(cx),float(cy),s[1].start,s[1].stop,s[0].start,s[0].stop))
print(len(res))
areas=sorted(r[1] for r in res)
print(areas[:20],areas[-20:])
json.dump(res,open('results/components.json','w'))
