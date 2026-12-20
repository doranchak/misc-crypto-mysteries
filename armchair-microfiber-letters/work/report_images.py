# Report figures: direction overlay, glyph crops, OP tracing crops.
import sys, json, cv2, numpy as np
from PIL import Image
photo, prints, boxes_f, out = sys.argv[1:5]
im = cv2.imread(photo); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
d = cv2.GaussianBlur(g,(0,0),2.2) - cv2.GaussianBlur(g,(0,0),14)
gs = cv2.GaussianBlur(g,(0,0),3)
gx = cv2.Sobel(gs,cv2.CV_32F,1,0); gy = cv2.Sobel(gs,cv2.CV_32F,0,1)
Jxx = cv2.GaussianBlur(gx*gx,(0,0),5); Jyy = cv2.GaussianBlur(gy*gy,(0,0),5); Jxy = cv2.GaussianBlur(gx*gy,(0,0),5)
ang = (-(np.degrees(0.5*np.arctan2(2*Jxy, Jxx-Jyy))+90)) % 180
mask = d < np.percentile(d, 4)
base = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR).astype(np.float32)*0.55 + 60
fw = mask&(ang>=50)&(ang<100); bk = mask&(ang>=100)&(ang<160); fl = mask&((ang<30)|(ang>=160)); ot = mask&~(fw|bk|fl)
base[fw] = (0,140,255)    # orange  '/'
base[bk] = (230,120,20)   # blue    '\'
base[fl] = (70,190,70)    # green   flat
base[ot] = (190,90,190)   # purple  other
cv2.imwrite(out+'/direction_overlay.png', base.astype(np.uint8))
e = cv2.imread(out+'/enhanced.png', 0)
for b in json.load(open(boxes_f)):
    x0,y0,x1,y1 = b['box']; m = 6
    c = e[max(0,y0-m):y1+m, max(0,x0-m):x1+m]
    c = cv2.resize(c, None, fx=1.0, fy=1.0)
    cv2.imwrite(f"{out}/g_{b['id']}.png", c)
P = Image.open(prints).convert('RGB')
P.crop((350,1060,900,1230)).save(out+'/op_tracing_bottom.jpg', quality=90)
P.crop((380,370,910,510)).save(out+'/op_tracing_top.jpg', quality=90)
P.crop((200,90,880,280)).save(out+'/op_tracing_yellow.jpg', quality=90)
P.save(out+'/printouts.jpg', quality=88)
