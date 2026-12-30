import sys
from PIL import Image, ImageOps, ImageDraw, ImageFont
im=Image.open('/Users/doranchak/Downloads/reddit-codes/91/gbs9f7cc1ofh1.jpg').convert('L')
im=ImageOps.autocontrast(im,cutoff=1)
L=[280,466,654,841,1029,1215,1402,1589,1773,1957]
G={1:(187,8),2:(186.5,13),3:(186,18),4:(185.5,24),5:(185,29),6:(185,30),7:(185.5,26),8:(184.5,36),9:(184,41)}
font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',30)
def cell(r,c,pad=14):
    per,off=G[r]; k=c-1
    x0=int(off+k*per); x1=int(off+(k+1)*per)
    return im.crop((max(0,x0-pad),L[r-1]-4,min(3479,x1+pad),L[r]+6))
if __name__=='__main__':
    out=sys.argv[1]; scale=float(sys.argv[2]); ids=sys.argv[3:]
    cs=[(i,cell(*map(int,i.split('.')))) for i in ids]
    per_line=min(5,len(cs))
    w=int(max(c.width for _,c in cs)*scale)+20; h=int(max(c.height for _,c in cs)*scale)+45
    sheet=Image.new('L',(per_line*w,((len(cs)+per_line-1)//per_line)*h),255); d=ImageDraw.Draw(sheet)
    for n,(i,c) in enumerate(cs):
        c=c.resize((int(c.width*scale),int(c.height*scale)),Image.LANCZOS)
        X=(n%per_line)*w; Y=(n//per_line)*h
        sheet.paste(c,(X+10,Y+40)); d.text((X+w//2-30,Y+4),i,fill=0,font=font)
    sheet.save(out)
