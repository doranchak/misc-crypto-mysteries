import sys
from PIL import Image, ImageOps, ImageDraw
im = Image.open(sys.argv[1]).convert('L'); outdir = sys.argv[2]
P = [299,333,380,423,460,496,534,576,623,666,709,746,795,841,882,924,964,1000,1041,1080,1119,1160,1194,1230,1261,1302,1328,1361,1411]
j=0
for i in range(0,len(P),2):
    a=P[i]; b=P[i+1] if i+1<len(P) else a
    c = ImageOps.autocontrast(im.crop((140,a-24,1010,b+22)), cutoff=1)
    c = c.resize((int(c.width*1.6), int(c.height*1.6)), Image.LANCZOS).convert('RGB')
    ImageDraw.Draw(c).rectangle((0,0,8,8), fill=(255,0,0))
    c.save(f'{outdir}/L{j}.png'); j+=1
print(j)
