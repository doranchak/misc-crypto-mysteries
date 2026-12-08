import pickle,json,sys
from PIL import Image,ImageDraw
A=pickle.load(open('work/align2.pkl','rb'))
toks=A['toks'];ops=A['ops'];pt=A['pt']
key={int(k):v for k,v in json.load(open('work/key_align.json')).items()}
cases=[]
for n,o in enumerate(ops):
    if o[0] in 'IS':
        t=toks[o[1]]; cases.append((t,o[0]+' '+str(t['t'])+' '+str(key.get(t['t']))))
    elif o[0]=='D':
        k=n
        while ops[k][1] is None: k-=1
        t=toks[ops[k][1]]; cases.append((t,'D missing '+pt[o[2]]))
# dedupe by location
seen=set();uc=[]
for t,l in cases:
    k=(t['page'],t['col'],t['row'])
    if k in seen: continue
    seen.add(k);uc.append((t,l))
pages={}
tiles=[]
for t,l in uc:
    p=t['page']
    if p not in pages: pages[p]=Image.open(f'source/P{p:02d}.jpg').convert('RGB')
    im=pages[p].copy(); dr=ImageDraw.Draw(im)
    dr.rectangle((t['x0']-4,t['y0']-4,t['x1']+4,t['y1']+4),outline='red',width=4)
    cx=(t['x0']+t['x1'])//2;cy=(t['y0']+t['y1'])//2
    c=im.crop((cx-170,cy-300,cx+170,cy+300)).resize((170,300))
    d=ImageDraw.Draw(c); d.rectangle((0,0,170,24),fill='white'); d.text((2,2),f"p{p}c{t['col']}r{t['row']} {l}",fill='blue')
    tiles.append(c)
W=8
for s in range(0,len(tiles),24):
    chunk=tiles[s:s+24]
    M=Image.new('RGB',(170*W,300*((len(chunk)+W-1)//W)),'white')
    for i,c in enumerate(chunk): M.paste(c,((i%W)*170,(i//W)*300))
    M.save(f'{sys.argv[1]}/anom_{s//24}.png')
print(len(tiles))
