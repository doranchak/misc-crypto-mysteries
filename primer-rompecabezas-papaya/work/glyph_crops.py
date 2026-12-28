import sys
from PIL import Image
D = sys.argv[1]
im = Image.open(f"{D}/src/user-supplied/post_image.jpg")
# boxes in original-image pixels (x0,y0,x1,y1)
key = {"k1_P_C": (250,850,620,1110), "k2_A_3bars": (720,840,1210,1110), "k3_A_bar_slash": (1320,840,1760,1130),
       "k4_P_square": (1830,860,2180,1110), "k5_Y_bar": (2270,860,2560,1140), "k6_A_hook": (2640,800,2950,1160)}
sym = {"s1": (100,1320,300,1520), "s2": (360,1320,560,1520), "s3": (600,1300,920,1520),
       "s4": (940,1290,1140,1520), "s5": (1190,1310,1390,1500), "s6": (1470,1240,1680,1590)}
for n,b in list(key.items())+list(sym.items()):
    c = im.crop(b); c.save(f"{D}/img/{n}.jpg", quality=90)
# contact sheets for viewing
def sheet(names, boxes, out, h=220):
    ims=[im.crop(boxes[n]) for n in names]
    ims=[i.resize((int(i.width*h/i.height),h)) for i in ims]
    W=sum(i.width for i in ims)+10*(len(ims)-1)
    S=Image.new("RGB",(W,h),"white"); x=0
    for i in ims: S.paste(i,(x,0)); x+=i.width+10
    S.save(out, quality=88)
sheet(list(key), key, f"{D}/img/sheet_key.jpg")
sheet(list(sym), sym, f"{D}/img/sheet_symbols.jpg")
print("ok")
