import sys, numpy as np, cv2
for name,path in [('orig','src/reddit/hr.png'),('hint','src/imgur/A4PnF6z.png')]:
    im=cv2.imread(path).astype(int)
    b,g,r=im[...,0],im[...,1],im[...,2]
    mn=np.minimum(np.minimum(r,g),b); mx=np.maximum(np.maximum(r,g),b)
    for t in (200,215,230):
        m=(mn>t)
        print(name,t,m.sum())
    m=((mn>215)).astype(np.uint8)*255
    cv2.imwrite(f'results/mask_{name}.png',m)
