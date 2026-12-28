# Stack observed (bicubic zoom) above reconstruction for each line half.
import sys, json, subprocess
from PIL import Image, ImageOps, ImageDraw
thumb, atoms, outdir, Z = sys.argv[1], sys.argv[2], sys.argv[3], 18
sys.path.insert(0, sys.argv[4])
im = ImageOps.autocontrast(Image.open(thumb).convert('L'), cutoff=0.5)
bands = [(2,13),(12,24),(23,34),(33,45),(43,55),(54,65),(64,76)]
for i,(y0,y1) in enumerate(bands):
    for h,(x0,x1) in enumerate([(2,72),(66,138)]):
        top = im.crop((x0,y0,x1,y1)).resize(((x1-x0)*Z,(y1-y0)*Z), Image.BICUBIC).convert('RGB')
        subprocess.run(['/opt/homebrew/bin/python3.11','-I',sys.argv[4]+'/render_atoms.py',atoms,outdir+'/_r.png',str(Z),f'{x0},{y0},{x1},{y1}'],check=True)
        bot = Image.open(outdir+'/_r.png')
        c = Image.new('RGB',(top.width, top.height*2+6),(255,255,255)); c.paste(top,(0,0)); c.paste(bot,(0,top.height+6))
        dr = ImageDraw.Draw(c)
        for X in range(x0, x1+1, 5):
            dr.line([((X-x0)*Z,top.height),((X-x0)*Z,top.height+6)], fill=(0,0,255))
            dr.text(((X-x0)*Z+2, top.height-12), str(X), fill=(0,0,255))
        c.save(f'{outdir}/C{i+1}{"ab"[h]}.png')
