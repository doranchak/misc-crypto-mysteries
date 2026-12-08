import numpy as np, pickle, sys, colorsys
from PIL import Image, ImageDraw
ccs,reps=pickle.load(open('work/ccs_cl.pkl','rb'))
G=pickle.load(open(sys.argv[2],'rb'))['groups']
p=int(sys.argv[1])
im=Image.open(f'source/P{p:02d}.jpg').convert('RGB')
dr=ImageDraw.Draw(im)
k=0
for gid,g in G.items():
    if ccs[g[0]]['page']!=p: continue
    y0=min(ccs[i]['y0'] for i in g);y1=max(ccs[i]['y1'] for i in g)
    x0=min(ccs[i]['x0'] for i in g);x1=max(ccs[i]['x1'] for i in g)
    r,gg,b=colorsys.hsv_to_rgb((k*0.37)%1,1,0.9); k+=1
    dr.rectangle((x0-4,y0-4,x1+4,y1+4),outline=(int(r*255),int(gg*255),int(b*255)),width=5)
im=im.resize((1200,1500)); im.save(sys.argv[3])
