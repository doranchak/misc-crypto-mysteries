# For X-with-top-bar glyphs (S vs G): measure ink just above the top bar centre (G has a small stem/dot there).
from PIL import Image
import numpy as np
base='/Users/doranchak/projects/github/misc-crypto-mysteries/friend-journal-ligature-script/'
L={'8att':('8attcdwd157i1',[(11,41),(71,95),(120,150),(179,205),(229,259),(284,313),(338,368),(392,422),(447,476),(506,531),(556,581)]),
   'kvc6':('kvc6qjwd157i1',[(10,45),(81,109),(139,174),(203,238),(267,303),(332,367),(401,445),(450,496),(525,560)])}
items=[('S suspicious','kvc6',8,198,222),('S bryson','kvc6',8,65,90),('S last','kvc6',5,170,192),('S this','kvc6',3,30,50),
       ('S entries','kvc6',3,690,712),('S first','kvc6',3,252,270),('S hands','kvc6',6,545,565),
       ('G going1','kvc6',8,698,722),('G going2','kvc6',8,758,780),('G night','8att',4,410,427),('G fight','8att',8,525,545),
       ('G glory','8att',11,10,32),('G gone','8att',3,128,146),('G ridge','8att',7,570,590),('G get','8att',9,958,980),
       ('? solders-1','8att',9,846,870),('? solders-last','8att',9,928,952),('? line2 img2','kvc6',2,108,132),('? line2 img1','8att',2,98,122)]
cache={}
for lab,img,li,x0,x1 in items:
    n,ls=L[img]
    if n not in cache: cache[n]=np.array(Image.open(base+'results/'+n+'_strip.png').convert('L')).astype(float)
    A=cache[n]; y0,y1=ls[li-1]; y0-=6; y1+=4
    sub=A[y0:y1,x0:x1]
    dark=sub<130
    # top bar: first row (from top) with a horizontal dark run >= 8
    rows=[r for r in range(dark.shape[0]) if dark[r].sum()>=8]
    if not rows: print(lab,'no bar'); continue
    r=rows[0]
    cols=np.where(dark[r])[0]; cx=int((cols.min()+cols.max())/2)
    win=sub[max(0,r-6):max(0,r-1), max(0,cx-3):cx+4]
    print('%-16s bar_row=%2d centre=%2d  min_above=%5.1f  mean_above=%5.1f'%(lab,r,cx,win.min() if win.size else -1,win.mean() if win.size else -1))
