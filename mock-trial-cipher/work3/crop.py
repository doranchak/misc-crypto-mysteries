import sys
from PIL import Image, ImageOps
import numpy as np
im=Image.open('higher-resolution.webp').convert('RGB')
A=np.array(im).astype(float)
red=A[...,0]
# stretch red channel: ink <=130 -> dark, >=200 -> white
def enh(arr):
    v=np.clip((arr-70)/(190-70),0,1)
    return Image.fromarray((v*255).astype(np.uint8))
def crop(name,y0,y1,x0,x1,scale=3,mode='red'):
    if mode=='red': c=enh(red[y0:y1,x0:x1])
    else: c=im.crop((x0,y0,x1,y1))
    c=c.resize(((x1-x0)*scale,(y1-y0)*scale),Image.LANCZOS)
    c.save(name)
if __name__=='__main__':
    a=sys.argv
    crop(a[1],*map(int,a[2:6]),scale=int(a[6]) if len(a)>6 else 3,mode=a[7] if len(a)>7 else 'red')
