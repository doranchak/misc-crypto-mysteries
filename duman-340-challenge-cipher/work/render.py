from PIL import Image, ImageDraw, ImageFont
c=''.join(l.strip() for l in open('cipher.txt'))
pt=open('plaintext.txt').read().strip()
key=(10,49,51,29,26,25)
COLS=['#c0392b','#2471a3','#1e8449','#b9770e','#7d3c98','#117a65']
font=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',30)
fsm=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',22)
cw,ch=34,42; W=17; R=20; pad=30; gap=60
w=pad*2+W*cw*2+gap; h=pad*2+R*ch+40
img=Image.new('RGB',(w,h),'#fbf8f1'); d=ImageDraw.Draw(img)
d.text((pad,8),'ciphertext (colour = position mod 6)',font=fsm,fill='#333')
d.text((pad+W*cw+gap,8),'plaintext (Gulliver\'s Travels II.8)',font=fsm,fill='#333')
for i,(x,p) in enumerate(zip(c,pt)):
    r,col=divmod(i,W)
    X=pad+col*cw; Y=pad+20+r*ch
    d.rectangle([X+1,Y+1,X+cw-2,Y+ch-2],fill='#ffffff',outline='#e5ded0')
    d.text((X+cw/2,Y+ch/2),x,font=font,fill=COLS[i%6],anchor='mm')
    X2=pad+W*cw+gap+col*cw
    d.rectangle([X2+1,Y+1,X2+cw-2,Y+ch-2],fill='#ffffff',outline='#e5ded0')
    d.text((X2+cw/2,Y+ch/2),p.upper(),font=font,fill=COLS[i%6],anchor='mm')
# arrow
ax=pad+W*cw+gap//2; ay=pad+20+R*ch//2
d.polygon([(ax-14,ay-18),(ax+14,ay),(ax-14,ay+18)],fill='#555')
img.save('../img/cipher_and_plaintext.png')
# plain cipher grid only
w2=pad*2+W*cw; img2=Image.new('RGB',(w2,pad*2+R*ch),'#ffffff'); d2=ImageDraw.Draw(img2)
for i,x in enumerate(c):
    r,col=divmod(i,W)
    d2.text((pad+col*cw+cw/2,pad+r*ch+ch/2),x,font=font,fill='#111',anchor='mm')
img2.save('../img/ciphertext_17x20.png')
print(img.size, img2.size)
