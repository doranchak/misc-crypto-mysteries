import sys; sys.path.insert(0,'work3')
from PIL import Image
from lines import L
for li in L:
    a=Image.open(f'work3/crops/l{li:02d}a.png'); b=Image.open(f'work3/crops/l{li:02d}b.png')
    w=max(a.width,b.width); im=Image.new('L',(w,a.height+b.height+10),255)
    im.paste(a,(0,0)); im.paste(b,(0,a.height+10)); im.save(f'work3/crops/L{li:02d}.png')
