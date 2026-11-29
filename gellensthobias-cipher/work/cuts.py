"""Propose glyph cut points per line from the sheared ink column profile; draw numbered cuts."""
import numpy as np, json, sys
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
SRC='/Users/doranchak/projects/github/misc-crypto-mysteries/gellensthobias-cipher/original.png'
OUT=sys.argv[1]
rgb=np.array(Image.open(SRC).convert('RGB')).astype(float)
g=rgb.min(axis=2); bl=rgb[...,2]-rgb[...,0]
bg=ndi.uniform_filter(g,81)
ink=(g<bg*0.80)&(bl<12)
ink=ndi.binary_opening(ink,np.ones((3,3)))
img=Image.open(SRC)
def center(line):
    if line=='T1': return 590,0
    if line=='T2': return 825,0
    k=int(line[1:])-1
    return 1100+130*k, (0.0 if k<14 else 0.045)
names=['T1','T2']+[f'L{k:02d}' for k in range(1,22)]
allcuts={}
try: font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',22)
except: font=None
for nm in names:
    c,s=center(nm)
    X0,X1=240,1960
    prof=np.zeros(X1-X0)
    strip=np.zeros((190,X1-X0),bool)
    for x in range(X0,X1):
        yc=int(round(c+s*(x-300)))
        col=ink[yc-105:yc+85,x]; strip[:,x-X0]=col
        prof[x-X0]=col.sum()
    sm=np.convolve(prof,np.ones(5)/5,mode='same')
    cuts=[]
    for i in range(3,len(sm)-3):
        if sm[i]<=sm[i-1] and sm[i]<=sm[i+1] and sm[i]<=14:
            if cuts and i-cuts[-1]<14:
                if sm[i]<sm[cuts[-1]]: cuts[-1]=i
                continue
            cuts.append(i)
    # drop cuts in long empty runs except their ends
    keep=[]
    for i in cuts:
        lo=max(0,i-12); hi=min(len(sm),i+12)
        if sm[lo:hi].max()<1: continue
        keep.append(i)
    allcuts[nm]=[k+X0 for k in keep]
    # draw sheared strip image
    crop=np.zeros((190,X1-X0,3),np.uint8)
    arr=np.array(img)
    for x in range(X0,X1):
        yc=int(round(c+s*(x-300))); crop[:,x-X0]=arr[yc-105:yc+85,x,:3]
    im=Image.fromarray(crop).resize(((X1-X0)*3//2,190*3//2),Image.LANCZOS)
    d=ImageDraw.Draw(im)
    for j,k in enumerate(keep):
        xx=k*3//2
        d.line([(xx,20),(xx,285)],fill=(255,0,0),width=1)
        d.text((xx+2,0 if j%2==0 else 262),str(j),fill=(220,0,0),font=font)
    w=im.size[0]
    im.crop((0,0,w//2+30,285)).save(f'{OUT}/cut_{nm}_a.png')
    im.crop((w//2-30,0,w,285)).save(f'{OUT}/cut_{nm}_b.png')
json.dump(allcuts,open('cuts.json','w'))
print({k:len(v) for k,v in allcuts.items()})
