import pickle,collections
from PIL import Image, ImageDraw
seq=pickle.load(open('work/seq.pkl','rb'))
c=collections.Counter(it['t'] for it in seq)
types=[t for t,v in c.most_common(24)]
sc=0.04
pw=int(2400*sc); ph=int(2870*sc)
M=Image.new('RGB',(14*(pw+4)+60,len(types)*(ph+6)),'white');dr=ImageDraw.Draw(M)
for r,t in enumerate(types):
    y0=r*(ph+6)
    dr.text((2,y0+ph//2),str(t),fill='black')
    for p in range(14):
        x0=60+p*(pw+4)
        dr.rectangle((x0,y0,x0+pw,y0+ph),outline=(200,200,200))
        for it in seq:
            if it['page']==p+1:
                cx=x0+(it['x0']+it['x1'])/2*sc; cy=y0+(it['y0']+it['y1'])/2*sc
                if it['t']==t: dr.ellipse((cx-3,cy-3,cx+3,cy+3),fill='red')
M.save('work/posmap.png');print(M.size)
