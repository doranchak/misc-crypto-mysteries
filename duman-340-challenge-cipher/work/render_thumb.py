from PIL import Image, ImageDraw, ImageFont
c=''.join(l.strip() for l in open('cipher.txt')); pt=open('plaintext.txt').read().strip()
COLS=['#c0392b','#2471a3','#1e8449','#b9770e','#7d3c98','#117a65']
font=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',34)
cw,ch=38,46; W=17; R=4; pad=14; gap=44
w=pad*2+W*cw; h=pad*2+2*R*ch+gap
img=Image.new('RGB',(w,h),'#fbf8f1'); d=ImageDraw.Draw(img)
for block,(txt,up) in enumerate([(c,False),(pt,True)]):
    y0=pad+block*(R*ch+gap)
    for i in range(R*W):
        r,col=divmod(i,W); X=pad+col*cw; Y=y0+r*ch
        d.rectangle([X+1,Y+1,X+cw-2,Y+ch-2],fill='#ffffff',outline='#e5ded0')
        d.text((X+cw/2,Y+ch/2),txt[i].upper() if up else txt[i],font=font,fill=COLS[i%6],anchor='mm')
ax=w//2; ay=pad+R*ch+gap//2
d.polygon([(ax-16,ay-12),(ax+16,ay-12),(ax,ay+12)],fill='#555')
img.save('../img/thumb_panel.png'); print(img.size)
