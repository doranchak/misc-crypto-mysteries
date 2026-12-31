"""Enhanced crops of the coded areas for the report (images/<BATES>[a-z].jpg).
Page images come from `pdfimages -png <pdf> <dir>/i` (i-000 = PDF page 1).
usage: mkimages.py PAGEDIR_FOR_EACH_PDF...  (edit CROPS below)"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from strips import enhance as _enh
import numpy as np

def enhance(im, mode):
    if mode != 'gray':
        return _enh(im, mode)
    g = np.asarray(im.convert('L')).astype(float)
    lo, hi = np.percentile(g, 1.5), np.percentile(g, 55)      # strokes -> black, paper -> white
    v = np.clip((g - lo) / max(1, hi - lo), 0, 1) ** 1.6
    return Image.fromarray((v * 255).astype('uint8'))

S = '/private/tmp/claude-501/s/891678706464/scratchpad'
# bates: (page image path, mode, [boxes x0,y0,x1,y1])
CROPS = {}
def add(pdf_first, imgdir, page, mode, *boxes):
    CROPS['EFTA%08d' % (pdf_first + page - 1)] = (f'{imgdir}/i-{page-1:03d}.png', mode, boxes)

D361 = f'{S}/efta/img'
add(2731361, D361, 2, 'color', (30, 0, 810, 1000))
add(2731361, D361, 4, 'color', (30, 0, 810, 780))
add(2731361, D361, 6, 'color', (580, 40, 730, 130), (30, 690, 790, 1065))
add(2731361, D361, 8, 'gray', (30, 60, 810, 960))
add(2731361, D361, 10, 'gray', (30, 580, 830, 1080))
add(2731361, D361, 12, 'gray', (30, 880, 830, 1080))
add(2731361, D361, 14, 'gray', (30, 0, 840, 1060))
add(2731361, D361, 16, 'color', (30, 620, 840, 1015))
add(2731361, D361, 20, 'color', (30, 720, 830, 1060))
add(2731361, D361, 22, 'gray', (30, 330, 520, 850))
add(2731361, D361, 24, 'gray', (30, 280, 840, 1070))
add(2731361, D361, 26, 'gray', (30, 30, 840, 1070))
add(2731361, D361, 29, 'gray', (60, 150, 810, 780))
add(2731361, D361, 31, 'gray', (30, 140, 840, 1010))

D393 = f'{S}/efta2/img'
add(2731393, D393, 4, 'gray', (60, 90, 799, 990))
add(2731393, D393, 14, 'gray', (60, 0, 799, 890))
add(2731393, D393, 16, 'gray', (60, 30, 799, 840))
D155 = f'{S}/x/EFTA00155037'
add(155037, D155, 10, 'gray', (460, 20, 868, 270), (60, 480, 868, 940))     # sonograms left out
D433 = f'{S}/x/EFTA02731433'
add(2731433, D433, 13, 'gray', (40, 700, 818, 1058))
add(2731433, D433, 14, 'gray', (560, 760, 818, 1058))
add(2731433, D433, 23, "gray", (40, 600, 760, 780))
D341 = f'{S}/x/EFTA02731341'
add(2731341, D341, 3, 'gray', (40, 620, 780, 810))
add(2731341, D341, 6, 'gray', (420, 790, 884, 1060))
add(2731341, D341, 16, 'gray', (500, 20, 884, 960), (40, 780, 470, 1020))   # sonogram (with label) left out

# pages with names (shown since 2026-12-30)
add(2731393, D393, 12, 'gray', (280, 10, 799, 180), (30, 880, 330, 980))
add(155037, D155, 2, 'gray', (40, 230, 868, 850))
add(155037, D155, 4, 'gray', (40, 380, 868, 980))
add(155037, D155, 6, 'gray', (30, 170, 868, 760))
add(2731433, D433, 3, 'gray', (30, 620, 760, 1000))
add(2731433, D433, 16, 'gray', (360, 150, 818, 440), (40, 580, 818, 1058))
add(2731433, D433, 18, 'gray', (30, 90, 160, 330), (30, 640, 818, 1058))
add(2731433, D433, 21, 'gray', (430, 0, 720, 95), (40, 640, 340, 1040))
add(2731433, D433, 27, 'gray', (30, 500, 818, 1058))
add(2731341, D341, 4, 'gray', (30, 90, 600, 430))
add(2731341, D341, 5, 'gray', (100, 620, 884, 1108))
add(2731341, D341, 12, 'gray', (420, 10, 884, 470), (520, 490, 884, 720), (30, 860, 884, 1108))
add(2731341, D341, 13, 'gray', (440, 10, 884, 750), (30, 830, 260, 1060))   # sonograms left out

if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images')
    only = set(sys.argv[1:])
    for bates, (path, mode, boxes) in CROPS.items():
        if only and bates not in only: continue
        im = Image.open(path).convert('RGB')
        for k, b in enumerate(boxes):
            x0, y0, x1, y1 = b
            c = enhance(im.crop((x0, y0, min(x1, im.width), min(y1, im.height))), mode)
            name = bates + ('' if len(boxes) == 1 else 'abcdefgh'[k]) + '.jpg'
            c.save(os.path.join(out, name), quality=82)
            print(name, c.size)
