import sys,glob,os
from PIL import Image,ImageDraw
files=sorted(glob.glob(sys.argv[1])); out=sys.argv[2]; cols=int(sys.argv[3]); tw=int(sys.argv[4]); per=int(sys.argv[5]); t0=float(sys.argv[6]); dt=float(sys.argv[7])
for p in range(0,len(files),per):
    chunk=files[p:p+per]
    ims=[Image.open(f).convert('RGB') for f in chunk]
    th=int(ims[0].height*tw/ims[0].width)
    rows=(len(ims)+cols-1)//cols
    S=Image.new('RGB',(cols*tw,rows*(th+14)),'white'); d=ImageDraw.Draw(S)
    for i,(f,im) in enumerate(zip(chunk,ims)):
        x=(i%cols)*tw;y=(i//cols)*(th+14)
        S.paste(im.resize((tw,th)),(x,y+14))
        idx=p+i; t=t0+idx*dt
        d.text((x+2,y+1),f"{idx+1} {int(t//60)}:{t%60:04.1f}",fill='black')
    S.save(f"{out}_{p//per:02d}.jpg",quality=80)
