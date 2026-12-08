import pickle,json,collections
from PIL import Image, ImageDraw, ImageFont
A=pickle.load(open('work/final_align.pkl','rb'))
order=A['order']; key={int(k):v for k,v in json.load(open('work/key_final.json')).items()}
pages={}
def crop(u,S=110):
    p=u['page']
    if p not in pages: pages[p]=Image.open(f'source/P{p:02d}.jpg').convert('L')
    w=u['x1']-u['x0'];h=u['y1']-u['y0'];m=max(w,h)+16
    cx=(u['x0']+u['x1'])//2;cy=(u['y0']+u['y1'])//2
    c=pages[p].crop((cx-m//2,cy-m//2,cx+m//2,cy+m//2)).resize((S,S),Image.LANCZOS)
    return c
first={};cnt=collections.Counter()
for u in order:
    cnt[u['t']]+=1
    if u['t'] not in first and not u['null']: first[u['t']]=u
    if u['null'] and u['t'] not in first: first[u['t']]=u
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',40)
sm=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',16)
byL=collections.defaultdict(list)
for t,l in key.items(): byL[l].append(t)
S=110;maxn=max(len(v) for v in byL.values())
M=Image.new('L',(60+maxn*(S+8),26*(S+26)),255);dr=ImageDraw.Draw(M)
for r,l in enumerate(sorted(byL)):
    y=r*(S+26)
    dr.text((10,y+30),l,fill=0,font=font)
    for k,t in enumerate(sorted(byL[l],key=lambda t:-cnt[t])):
        x=60+k*(S+8); M.paste(crop(first[t],S),(x,y)); dr.text((x+2,y+S+2),f'×{cnt[t]}',fill=0,font=sm)
M.save('img/key_letters.png'); print(M.size)
# nulls
SMALL={45,3,37,0,9,11,16,29,40,63,68,13}
nt=sorted([t for t in first if first[t]['null']],key=lambda t:(t not in SMALL,-cnt[t]))
N=Image.new('L',(len(nt)*(S+8)+10,S+30),255);dn=ImageDraw.Draw(N)
for k,t in enumerate(nt):
    x=5+k*(S+8);N.paste(crop(first[t],S),(x,0));dn.text((x+2,S+4),f'×{cnt[t]}',fill=0,font=sm)
N.save('img/key_nulls.png');print(N.size)
