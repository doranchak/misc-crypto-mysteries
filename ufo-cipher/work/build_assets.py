#!/opt/homebrew/bin/python3.11
"""Assets for the report: per-glyph exemplar PNGs (medoid crop, line-only ink, alpha), check sheet, data.json.
Pipeline: segment.py -> glyphcut.py -> build_assets.py -> ../build_report.py"""
import sys, json, re, numpy as np
from PIL import Image
from scipy import ndimage
from collections import defaultdict
sys.path.insert(0,'.')
from solution import KEY, PLAIN, NOTES, PLAINTEXT, DISPLAY
im=np.array(Image.open('../page.jpg').convert('L')).astype(float)
dark=np.clip((200-im)/150,0,1)
ink=im<150; ink[548:,:]=False; ink[:,:28]=False
lab,n=ndimage.label(ink,structure=np.ones((3,3)))
lines=[l.split() for l in open('transcription.txt').read().split('\n') if l.strip()]
WB=json.load(open('wordboxes.json')); GB=json.load(open('glyphboxes.json'))
# line centre = median y of the line's word-box centres; component belongs to line whose centre is nearest its centroid
centres=np.array([np.median([(b[1]+b[3])/2 for b in ws]) for ws in WB])
com=ndimage.center_of_mass(ink,lab,range(1,n+1))
comp_line=np.array([-1]+[int(np.argmin(abs(centres-c[0]))) for c in com])
H=19
crops=defaultdict(list)
for k,(ln,lw) in enumerate(zip(lines,GB)):
    cy=int(round(centres[k])); keep=(comp_line[lab]==k)&(lab>0)
    # soft ink restricted to the line's components (dilate mask by 1px to keep antialiased edges)
    keep=ndimage.binary_dilation(keep,iterations=2)
    for w,gbs,wb in zip(ln,lw,WB[k]):
        wy=int(round((wb[1]+wb[3])/2))      # word centre: lines slant, so the line centre misplaces some words
        for c,(x0,y0,x1,y1) in zip(w,gbs):
            a=(dark*keep)[wy-H:wy+H+1, x0-1:x1+2]
            crops[c].append(dict(a=a,box=[x0,y0,x1,y1],line=k))
def norm(a):
    img=Image.fromarray((a*255).astype(np.uint8)).resize((24,39)); return np.array(img,float)/255
ex={}
PREF={'8':(9,0),'G':(10,1),'K':(13,0)}   # hand-picked cleaner exemplars: (line, nth occurrence on that line)
for c,lst in crops.items():
    if len(lst)==1: ex[c]=lst[0]; continue
    tot=np.array([d['a'].sum() for d in lst]); ok=[d for d,t in zip(lst,tot) if t>=np.median(tot)*0.8]
    V=np.array([norm(d['a']).ravel() for d in ok]); V=V/np.linalg.norm(V,axis=1,keepdims=True)
    D=((V[:,None,:]-V[None,:,:])**2).sum(-1).sum(1)
    ex[c]=ok[int(np.argmin(D))]
    if c in PREF:
        cand=[d for d in lst if d['line']==PREF[c][0]]
        ex[c]=cand[PREF[c][1]]
    print(c, len(lst), 'ink sums', np.round(np.sort(tot)[::-1][:6],1), 'chosen box', ex[c]['box'], 'line', ex[c]['line'])
names={}
for c,d in ex.items():
    L=KEY[c]+('2' if c=='1' else '')
    a=d['a']; cols=np.where(a.max(0)>0.15)[0]
    if len(cols): a=a[:,max(0,cols[0]-1):cols[-1]+2]
    rgba=np.zeros(a.shape+(4,),np.uint8); rgba[...,0]=45; rgba[...,1]=32; rgba[...,2]=28; rgba[...,3]=(np.clip(a*1.3,0,1)*255).astype(np.uint8)
    Image.fromarray(rgba,'RGBA').resize((a.shape[1]*2,a.shape[0]*2),Image.LANCZOS).save(f'../img/glyphs/{L}.png')
    names[c]=L
# data for the page
words=[]
for k,(ln,lw,wb,pl) in enumerate(zip(lines,GB,WB,PLAIN)):
    for j,(w,gbs,b,p) in enumerate(zip(ln,lw,wb,pl)):
        words.append(dict(line=k,idx=j,cipher=w,scr=''.join(KEY[c] for c in w),plain=DISPLAY.get((k,j),p),tag=('YEARS OBAMA' if p=='YEARSOBAMA' else p),box=b,glyphs=gbs,note=NOTES.get((k,j),'')))
counts=defaultdict(int)
for l in lines:
    for w in l:
        for c in w: counts[c]+=1
keyrows=sorted([dict(label=c,letter=KEY[c],img=names[c],count=counts[c]) for c in KEY], key=lambda r:(r['letter'],r['label']=='1'))
# decoder word list: frequent words grouped by sorted letters
voc=[]
for i,line in enumerate(open('vocab100k.txt')):
    if i>=16000: break
    w=line.split()[0].upper()
    if w.isalpha() and (len(w)>1 or w in 'AI'): voc.append(w)
for p in [x for l in PLAIN for x in l]+['WHO','CHRIST','ANTICHRIST','YEARS','OBAMA','UFO','UFOS']:
    if p not in voc: voc.append(p)
ana=defaultdict(list)
for w in voc:
    k=''.join(sorted(w))
    if w not in ana[k]: ana[k].append(w)
data=dict(lines=[' '.join(l) for l in lines], words=words, key=keyrows, plaintext=PLAINTEXT,
          ana={k:' '.join(v[:4]) for k,v in ana.items()}, page=[744,1023])
json.dump(data,open('data.json','w'),separators=(',',':'))
print('glyph images',len(names),'words',len(words),'anagram keys',len(ana))
