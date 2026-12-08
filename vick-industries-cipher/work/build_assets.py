"""Build web assets + data.json for index.html from work/final_align.pkl."""
import pickle,json,collections,re,os,numpy as np
from PIL import Image
A=pickle.load(open('work/final_align.pkl','rb'))
order=A['order']; pt=A['pt']; ops=A['ops']
key={int(k):v for k,v in json.load(open('work/key_final.json')).items()}
ccs,_=pickle.load(open('work/ccs_cl.pkl','rb'))
SMALL={45,3,37,0,9,11,16,29,40,63,68,13}
def mask(u):
    m=np.zeros((u['y1']-u['y0'],u['x1']-u['x0']),bool)
    for i in u['cc']:
        d=ccs[i];h,w=d['shape'];bm=np.unpackbits(d['bm'])[:h*w].reshape(h,w).astype(bool)
        m[d['y0']-u['y0']:d['y1']-u['y0'],d['x0']-u['x0']:d['x1']-u['x0']]|=bm
    return m
# --- unify one-off types with an identical glyph of the same letter
first={}
for u in order: first.setdefault(u['t'],u)
def same(m1,m2):
    if abs(m1.shape[0]-m2.shape[0])>6 or abs(m1.shape[1]-m2.shape[1])>6: return False
    H=max(m1.shape[0],m2.shape[0])+8;W=max(m1.shape[1],m2.shape[1])+8
    A_=np.zeros((H,W),bool);A_[4:4+m1.shape[0],4:4+m1.shape[1]]=m1;best=1e9
    for dy in range(-4,5):
        for dx in range(-4,5):
            B=np.zeros((H,W),bool);B[4+dy:4+dy+m2.shape[0],4+dx:4+dx+m2.shape[1]]=m2;best=min(best,np.count_nonzero(A_^B))
    return best/max(m1.sum(),m2.sum())<0.12
cnt=collections.Counter(u['t'] for u in order)
remap={}
for t,u in first.items():
    if u['null'] or cnt[t]>2: continue
    for t2,u2 in first.items():
        if t2==t or u2['null'] or key.get(t2)!=key.get(t) or cnt[t2]<cnt[t]: continue
        if same(mask(u),mask(u2)): remap[t]=t2; break
for u in order:
    if u['t'] in remap: u['t']=remap[u['t']]
print('unified',remap)
cnt=collections.Counter(u['t'] for u in order)
# --- labels
lab={}
byL=collections.defaultdict(list)
for t in cnt:
    if first[t]['null']: continue
    byL[key[t]].append(t)
for l,ts in byL.items():
    for i,t in enumerate(sorted(ts,key=lambda t:(-cnt[t],t))): lab[t]=f'{l}{i+1}'
pins=sorted([t for t in cnt if t in SMALL],key=lambda t:(-cnt[t],t))
maze=sorted([t for t in cnt if first[t]['null'] and t not in SMALL],key=lambda t:(-cnt[t],t))
for i,t in enumerate(pins): lab[t]=f'p{i+1}'
for i,t in enumerate(maze): lab[t]=f'm{i+1}'
# --- sprite sheet (scale 0.5, cell 100x100, glyph centred, native size kept)
SC=0.5;CELL=100
types=sorted(cnt,key=lambda t:(lab[t][0] in 'pm' and first[t]['null'],lab[t][0] if not first[t]['null'] else lab[t][0], int(re.sub('[^0-9]','',lab[t]))))
types=sorted(cnt,key=lambda t:((1 if t in SMALL else 2) if first[t]['null'] else 0, re.sub('[0-9]','',lab[t]), int(re.sub('[^0-9]','',lab[t]))))
COLS=16;rows=(len(types)+COLS-1)//COLS
sheet=Image.new('LA',(COLS*CELL,rows*CELL),(0,0))
gl={}
for i,t in enumerate(types):
    u=first[t]; m=mask(u); h,w=m.shape
    im=Image.fromarray((m*255).astype(np.uint8)).resize((max(1,round(w*SC)),max(1,round(h*SC))),Image.LANCZOS)
    a=np.array(im); rgba=Image.fromarray(np.dstack([np.zeros_like(a),a]).astype(np.uint8),'LA')
    cx=(i%COLS)*CELL;cy=(i//COLS)*CELL
    ox=cx+(CELL-rgba.width)//2;oy=cy+(CELL-rgba.height)//2
    sheet.paste(rgba,(ox,oy),rgba)
    gl[lab[t]]=dict(i=i,w=rgba.width,h=rgba.height,n=cnt[t],L=(key[t] if not first[t]['null'] else ''),kind=('pin' if t in SMALL else 'maze') if first[t]['null'] else 'letter')
os.makedirs('img',exist_ok=True)
sheet.save('img/glyphs.png',optimize=True)
# --- page images
os.makedirs('img/pages',exist_ok=True)
PS=0.4
for p in range(1,15):
    im=Image.open(f'source/P{p:02d}.jpg').convert('L')
    im.resize((round(2400*PS),round(3000*PS)),Image.LANCZOS).save(f'img/pages/P{p:02d}.jpg',quality=82,optimize=True)
# --- per-unit data in decipher order
toks=[u for u in order if not u['null']]
note={}
units=[]
for i,u in enumerate(order):
    units.append([u['page'],u['col'],u['x0'],u['y0'],u['x1'],u['y1'],lab[u['t']],0 if u['null'] else 1,u.get('pt') or '',u.get('op') or ''])
# plaintext reference with punctuation, for display
txt=open('source/declaration_pg1.txt').read(); body=txt[txt.find('The unanimous'):txt.find('candid world.')+len('candid world.')]
body=re.sub(r'\s+',' ',body).replace('hath shown','hath shewn')
data=dict(units=units,glyphs=gl,cols=COLS,cell=CELL,ptext=body,pagescale=PS)
json.dump(data,open('work/data.json','w'),separators=(',',':'))
print('types',len(types),'sheet',sheet.size,'units',len(units))
# key listing
for l in sorted(byL): print(l,' '.join(f'{lab[t]}×{cnt[t]}' for t in sorted(byL[l],key=lambda t:(-cnt[t],t))))
print('pins',' '.join(f'{lab[t]}×{cnt[t]}' for t in pins)); print('maze',' '.join(f'{lab[t]}×{cnt[t]}' for t in maze))
