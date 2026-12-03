from PIL import Image
import numpy as np
im=np.array(Image.open('higher-resolution.webp').convert('RGB')).astype(int)
def show(name,y0,y1,x0,x1):
    p=im[y0:y1,x0:x1].reshape(-1,3)
    dark=p[p.sum(1)<450]
    print(name, len(dark))
    # cluster roughly by hue
    from collections import Counter
    q=Counter(tuple((c//32*32)) for c in dark)
    for k,v in q.most_common(12): print('  ',k,v)
show('line1 ink',300,350,330,800)
show('highlight l20',1640,1700,480,790)
show('brown note CAN I',1840,1880,690,1250)
