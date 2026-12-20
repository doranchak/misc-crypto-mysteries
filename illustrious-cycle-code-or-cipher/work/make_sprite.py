"""Cut every segmented glyph out of the background-normalised photo into one sprite sheet.
Sprite cell k = glyph k in READING order (C1 bottom->top, then C2 ...). Writes img/glyph_sprite.png
and work/sprite_index.json ([col, reading_index, code, sprite_k])."""
import json
from PIL import Image
im=Image.open('img/original_norm.png').convert('L')
boxes=json.load(open('work/glyph_boxes.json'))
src=[l for l in open('work/transcription_v1.txt').read().splitlines() if l and not l.startswith('#')]
CELL=48; PER=24; PAD=3
cells=[]
for c in range(1,7):
    b=boxes[str(c)]
    codes=''.join(ch for ch in src[c-1] if ch!=' ')
    assert ''.join(x[4] for x in b)==codes,(c,)
    for i,(y0,y1,x0,x1,code) in enumerate(b[::-1]):   # reading order = bottom->top
        cells.append((c,i,code,(x0-PAD,y0-PAD,x1+PAD,y1+PAD)))
rows=(len(cells)+PER-1)//PER
sheet=Image.new('L',(PER*CELL,rows*CELL),255)
idx=[]
for k,(c,i,code,box) in enumerate(cells):
    g=im.crop(box); w,h=g.size; s=max(w,h)
    sq=Image.new('L',(s,s),255); sq.paste(g,((s-w)//2,(s-h)//2))
    sq=sq.resize((CELL-4,CELL-4),Image.LANCZOS)
    sheet.paste(sq,((k%PER)*CELL+2,(k//PER)*CELL+2)); idx.append([c,i,code,k])
sheet.save('img/glyph_sprite.png',optimize=True)
json.dump({'cell':CELL,'per':PER,'n':len(cells),'glyphs':idx},open('work/sprite_index.json','w'))
ws=[b[3]-b[2] for c in boxes.values() for b in c]; hs=[b[1]-b[0] for c in boxes.values() for b in c]
print(len(cells),'glyphs; sheet',sheet.size,'median w,h',sorted(ws)[len(ws)//2],sorted(hs)[len(hs)//2])
