#!/opt/homebrew/bin/python3.11
"""Assets for the report from higher-resolution.webp and the Wingdings 3 font:
img/hr/line_NN.jpg (colour strip), img/hr/line_NN_clean.png (red channel: highlighter removed),
img/hr/font_NN.png (my transcription rendered in Wingdings 3), img/wingdings3_key.png, work3/sprites.json."""
import os, sys, json, base64, io
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE+'/..'); sys.path.insert(0,HERE)
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from lines import L
from reading_data import R
FP='/System/Library/Fonts/Supplemental/Wingdings 3.ttf'
ARIAL='/System/Library/Fonts/Supplemental/Arial.ttf'
os.makedirs('img/hr',exist_ok=True)
src=Image.open('higher-resolution.webp').convert('RGB'); A=np.array(src).astype(float)
X0,X1=290,1440
CLEAN={4,14,17,18,20,23,26}          # lines touched by highlighter or marker notes
for li,(y0,y1) in L.items():
    src.crop((X0,y0,X1,y1)).save(f'img/hr/line_{li:02d}.jpg',quality=88)
    if li in CLEAN:
        v=np.clip((A[y0:y1,X0:X1,0]-70)/(190-70),0,1)
        Image.fromarray((v*255).astype(np.uint8)).save(f'img/hr/line_{li:02d}_clean.png',optimize=True)

def glyph(ch):            # character to draw with the symbol font
    return chr(0xF000+ord(ch)) if ord(ch)<0x100 else ch
def render(text,size=46,pad=10):
    wf=ImageFont.truetype(FP,size,encoding='symb'); af=ImageFont.truetype(ARIAL,size)
    adv=[]
    for ch in text:
        if ch==' ': adv.append(('sp',size*0.55))
        elif ch=='‐': adv.append(('hy',af.getlength('-')+size*0.15))
        else:
            bb=wf.getbbox(glyph(ch)); adv.append((ch,max(bb[2]-bb[0],size*0.35)+size*0.12))
    W=int(sum(a for _,a in adv)+2*pad); H=int(size*1.35)
    im=Image.new('L',(W,H),255); d=ImageDraw.Draw(im); x=pad
    for (ch,a) in adv:
        if ch=='hy': d.text((x,size*0.05),'-',font=af,fill=0)
        elif ch!='sp':
            bb=wf.getbbox(glyph(ch)); d.text((x-bb[0],size*0.1),glyph(ch),font=wf,fill=0)
        x+=a
    return im
for li,txt,c,typed,note in R:
    render(typed).save(f'img/hr/font_{li:02d}.png',optimize=True)

# key chart: lowercase, capitals, punctuation, each glyph labelled
lab=ImageFont.truetype(ARIAL,22); wf=ImageFont.truetype(FP,58,encoding='symb')
rows=[list('abcdefghijklm'),list('nopqrstuvwxyz'),list('ABCDEFGHIJKLM'),list('NOPQRSTUVWXYZ'),list('.,?"!-\'')+[' ']]
CW,CH=96,104
img=Image.new('RGB',(CW*13,CH*len(rows)),'white'); d=ImageDraw.Draw(img)
for r,row in enumerate(rows):
    for c,ch in enumerate(row):
        x,y=c*CW,r*CH
        d.rectangle([x,y,x+CW-1,y+CH-1],outline='#d0d0d0')
        bb=wf.getbbox(glyph(ch)); gw=bb[2]-bb[0]
        d.text((x+(CW-gw)/2-bb[0],y+4-bb[1]+8),glyph(ch),font=wf,fill='black')
        t={' ':'nbsp'}.get(ch,ch); tw=lab.getlength(t)
        d.text((x+(CW-tw)/2,y+CH-28),t,font=lab,fill='#b00000')
img.save('img/wingdings3_key.png',optimize=True)

# sprites for the in-page encoder/decoder
sp={}
for o in list(range(0x21,0x7F))+[0xA0]:
    ch=chr(o); f=ImageFont.truetype(FP,40,encoding='symb'); bb=f.getbbox(glyph(ch))
    if bb[2]<=bb[0]: continue
    w=bb[2]-bb[0]+6; im=Image.new('L',(max(w,12),52),255); ImageDraw.Draw(im).text((3-bb[0],4),glyph(ch),font=f,fill=0)
    # make transparent PNG
    a=255-np.array(im); rgba=np.zeros(a.shape+(4,),np.uint8); rgba[...,3]=a
    buf=io.BytesIO(); Image.fromarray(rgba,'RGBA').save(buf,'PNG',optimize=True)
    sp[ch]=base64.b64encode(buf.getvalue()).decode()
json.dump(sp,open('work3/sprites.json','w'))
print('lines',len(L),'sprites',len(sp),'sprite bytes',sum(len(v) for v in sp.values()))
