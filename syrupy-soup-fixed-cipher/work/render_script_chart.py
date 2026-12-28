# Render reference charts of Baybayin (Tagalog) and Balinese consonants for visual comparison
from PIL import Image, ImageDraw, ImageFont
import sys
F = '/System/Library/Fonts/Supplemental/'
def chart(fontfile, chars, labels, out, size=90):
    f = ImageFont.truetype(F+fontfile, size)
    lf = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 22)
    n = len(chars); cols = 9; rows = (n+cols-1)//cols
    W, H = 170, 170
    im = Image.new('RGB', (cols*W, rows*H), 'white'); d = ImageDraw.Draw(im)
    for i,(c,l) in enumerate(zip(chars,labels)):
        x, y = (i%cols)*W, (i//cols)*H
        d.text((x+40, y+10), c, font=f, fill='black')
        d.text((x+10, y+140), l, font=lf, fill='red')
    im.save(out)
tag = [chr(c) for c in range(0x1700,0x1712)] + ['\u1703\u1712','\u1703\u1713','\u1703\u1714','\u1735','\u1736']
labs = ['a','i','u','ka','ga','nga','ta','da','na','pa','ba','ma','ya','ra','la','wa','sa','ha','ki','ku','k+','|','||']
chart('NotoSansTagalog-Regular.ttf', tag, labs, sys.argv[1])

def chart_mirror(fontfile, chars, labels, out, size=90):
    from PIL import ImageOps
    f = ImageFont.truetype(F+fontfile, size)
    lf = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 22)
    cols = 9; W, H = 170, 300
    rows = (len(chars)+cols-1)//cols
    im = Image.new('RGB', (cols*W, rows*H), 'white'); d = ImageDraw.Draw(im)
    for i,(c,l) in enumerate(zip(chars,labels)):
        x, y = (i%cols)*W, (i//cols)*H
        g = Image.new('RGB', (W, 130), 'white'); gd = ImageDraw.Draw(g)
        gd.text((40, 10), c, font=f, fill='black')
        im.paste(g, (x, y)); im.paste(ImageOps.mirror(g), (x, y+130))
        d.text((x+10, y+265), l+' (top=normal, below=mirror)' if i==0 else l, font=lf, fill='red')
    im.save(out)
if len(sys.argv) > 2:
    chart_mirror('NotoSansTagalog-Regular.ttf', tag[:18], labs[:18], sys.argv[2])
