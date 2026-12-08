import pickle,sys
from PIL import Image, ImageDraw
seq=pickle.load(open('work/seq.pkl','rb'))
t=int(sys.argv[1]); out=sys.argv[2]; n=int(sys.argv[3]) if len(sys.argv)>3 else 12
L=[it for it in seq if it['t']==t][:n]
tiles=[]
for it in L:
    im=Image.open(f"source/P{it['page']:02d}.jpg").convert('RGB')
    cx=(it['x0']+it['x1'])//2; cy=(it['y0']+it['y1'])//2
    box=(cx-200,cy-250,cx+200,cy+250)
    dr=ImageDraw.Draw(im); dr.rectangle((it['x0']-5,it['y0']-5,it['x1']+5,it['y1']+5),outline='red',width=4)
    c=im.crop(box).resize((200,250)); d=ImageDraw.Draw(c); d.text((3,3),f"p{it['page']}c{it['col']}",fill='blue')
    tiles.append(c)
M=Image.new('RGB',(200*min(6,len(tiles)),250*((len(tiles)+5)//6)),'white')
for i,c in enumerate(tiles): M.paste(c,((i%6)*200,(i//6)*250))
M.save(out)
