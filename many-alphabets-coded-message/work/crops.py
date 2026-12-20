# Cut one crop per item from the original photo (EXIF-rotated) for the report.
import json, sys
from PIL import Image, ImageOps
ITEMS = json.load(open(sys.argv[1]))
im = ImageOps.exif_transpose(Image.open(sys.argv[2]))
im.convert('RGB').resize((im.width//2, im.height//2), Image.LANCZOS).save(sys.argv[3]+'/page.jpg', quality=82)
sheet = Image.new('RGB', (5*260, ((len(ITEMS)+4)//5)*200), 'white')
for i, it in enumerate(ITEMS):
    x0,y0,x1,y1 = it['box']
    c = im.crop((x0-20,y0-20,x1+20,y1+20)).convert('RGB')
    c.thumbnail((640,360))
    c.save('%s/item%02d.jpg' % (sys.argv[3], i+1), quality=85)
    t = c.copy(); t.thumbnail((250,190)); sheet.paste(t, ((i%5)*260, (i//5)*200))
sheet.save(sys.argv[3]+'/_sheet.jpg', quality=80)
