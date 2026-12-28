from PIL import Image, ImageDraw, ImageFont
import sys
F='/System/Library/Fonts/Supplemental/'
sets = {
 'phoenician': ('NotoSansPhoenician-Regular.ttf', 0x10900, 22, "ʾ(A) B G D H(E) W Z Ḥ Ṭ Y(I) K L M N S ʿ(O) P Ṣ Q R Š T".split()),
 'olditalic': ('NotoSansOldItalic-Regular.ttf', 0x10300, 27, "A B C D E V Z H TH I K L M N SH O P SHE KU R S T U X PH KH F".split()),
}
fs = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 22)
for name,(font,base,n,labels) in sets.items():
    f = ImageFont.truetype(F+font, 80)
    W = 130; im = Image.new('RGB',(W*min(n,14), 160*((n+13)//14)),'white'); d=ImageDraw.Draw(im)
    for i in range(n):
        x=(i%14)*W; y=(i//14)*160
        d.text((x+20,y+5), chr(base+i), font=f, fill='black')
        d.text((x+10,y+125), labels[i], font=fs, fill='blue')
    im.save(sys.argv[1]+f'/{name}_chart.png')
