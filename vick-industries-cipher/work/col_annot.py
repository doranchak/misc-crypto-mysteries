import pickle,json,sys,collections
from PIL import Image,ImageDraw,ImageFont
seq=pickle.load(open('work/units.pkl','rb'))
A=pickle.load(open('work/align2.pkl','rb'))
key={int(k):v for k,v in json.load(open('work/key_align.json')).items()}
SMALL={45,3,37,0,9,11,16,29,40,63,68,13}
MAZE={56,129,104,64,106,55,116,54,110,114}
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',44)
def render(p,c,out):
    im=Image.open(f'source/P{p:02d}.jpg').convert('RGB')
    x0=59+int(297.5*(c-1))-30
    crop=im.crop((x0,40,x0+260,2900))
    W=Image.new('RGB',(260+120,2860),'white'); W.paste(crop,(0,0)); dr=ImageDraw.Draw(W)
    for it in seq:
        if it['page']!=p or it['col']!=c: continue
        t=it['t']
        if t in SMALL: lab,col='·',(150,150,150)
        elif t in MAZE: lab,col='#',(0,150,0)
        else: lab,col=key.get(t,'?'+str(t)),((200,0,0) if t in key else (0,0,255))
        bx=(it['x0']-x0,it['y0']-40,it['x1']-x0,it['y1']-40)
        dr.rectangle(bx,outline=col,width=3)
        dr.text((262 if (it['x0']-x0)>110 else 262+60,(bx[1]+bx[3])//2-22),lab,fill=col,font=font)
    W.resize((W.width//2,W.height//2)).save(out)
for arg in sys.argv[2:]:
    p,c=map(int,arg.split(':')); render(p,c,f'{sys.argv[1]}/col_p{p}c{c}.png')
