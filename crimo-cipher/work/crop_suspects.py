import json, glob, os, numpy as np
from PIL import Image, ImageDraw
S = "/Users/doranchak/Library/CloudStorage/GoogleDrive-doranchak@gmail.com/My Drive/Crypto/Crimo cipher/attachments/Crimo cipher - full book - image scans"
def key(s):
    b=os.path.basename(s); return int(b.split('(')[1].split(')')[0]) if '(' in b else 0
fs = sorted(glob.glob(S+'/*.jpg'), key=key)
def geometry(img):
    a = np.array(img.convert('L')) < 128
    rows = a.sum(1)
    on = rows > 20
    lines=[]; y=0
    while y < len(on):
        if on[y]:
            y0=y
            while y < len(on) and on[y]: y+=1
            if y-y0 > 15: lines.append((y0,y))
        y+=1
    geo=[]
    for y0,y1 in lines:
        cols = np.where(a[y0:y1].sum(0)>0)[0]
        geo.append((y0,y1,cols.min(),cols.max()))
    return geo
cache={}
def crop(pnum, row, col, w=6):
    if pnum not in cache:
        im = Image.open(fs[pnum]).convert('L'); cache[pnum]=(im, geometry(im))
    im, geo = cache[pnum]
    y0,y1,x0,x1 = geo[row-1]
    cw = (x1-x0+1)/86
    cx0 = int(x0 + (col-1-w)*cw); cx1 = int(x0 + (col+w)*cw)
    c = im.crop((max(cx0,0), y0-8, cx1, y1+8)).convert('RGB')
    d = ImageDraw.Draw(c)
    tx0 = x0 + (col-1)*cw - max(cx0,0)
    d.rectangle([tx0-1, 0, tx0+cw+1, c.height-1], outline=(255,0,0))
    return c.resize((c.width*3, c.height*3), Image.LANCZOS)
if __name__=='__main__':
    sus = json.load(open('ocr_suspects.json'))
    tiles=[]
    for pg,pos,row,col,ref,och,_ in sus:
        for copy in range(3):
            pnum = pg + 9*copy
            tiles.append(crop(pnum,row,col))
    W = max(t.width for t in tiles); H = sum(t.height+6 for t in tiles)
    sheet = Image.new('RGB',(W,H),'white'); y=0
    for t in tiles: sheet.paste(t,(0,y)); y+=t.height+6
    n=len(tiles)//2
    sheet.crop((0,0,W,sum(t.height+6 for t in tiles[:27]))).save('/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/34aa750d-3965-4973-a039-ad2004a51c53/scratchpad/sus_a.png')
    sheet.crop((0,sum(t.height+6 for t in tiles[:27]),W,H)).save('/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/34aa750d-3965-4973-a039-ad2004a51c53/scratchpad/sus_b.png')
    print(len(tiles), W, H)
