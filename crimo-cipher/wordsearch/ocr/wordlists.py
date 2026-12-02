"""Step 5: OCR the word list printed under each grid (puzzle page and solution
page separately) and the page number.  Output SCRATCH/wordlists.pkl and crops
SCRATCH/wl_<k>_<puzzle>.png for visual checking."""
import pickle
import re
import subprocess
import cv2
import numpy as np
import seg
from extract import SCRATCH

TESS = '/opt/homebrew/bin/tesseract'


def page_bounds(G, g):
    """x-range of the page that holds grid g."""
    same = sorted([h for h in G if h['k'] == g['k']], key=lambda h: h['pos'][:, :, 0].min())
    W = cv2.imread(seg.WS + '/' + g['image']).shape[1]
    if len(same) == 1:
        gl = g['pos'][:, :, 0].min()
        return int(max(0, gl - 4 * g['pitch'])), W
    gut = (same[0]['pos'][:, :, 0].max() + same[1]['pos'][:, :, 0].min()) / 2
    if g is same[0]:
        return 0, int(gut)
    return int(gut), W


def ocr(img, psm=6, extra=()):
    path = SCRATCH + '/_wl.png'
    cv2.imwrite(path, img)
    return subprocess.run([TESS, path, 'stdout', '--psm', str(psm), *extra],
                          capture_output=True, text=True).stdout


def main():
    G = pickle.load(open(SCRATCH + '/cells.pkl', 'rb'))
    res = {}
    for g in G:
        im = cv2.imread(seg.WS + '/' + g['image'])
        norm = seg.normalize(im)
        x0, x1 = page_bounds(G, g)
        ybot = int(np.nanmax(g['pos'][:, :, 1]) + 0.7 * g['pitch'])
        H = im.shape[0]
        reg = norm[ybot:H, x0:x1]
        # find text lines: rows with ink
        ink = (reg < 0.62).astype(np.uint8)
        prof = ink.sum(1)
        lines = []
        y = 0
        while y < len(prof):
            if prof[y] > 3:
                y0 = y
                while y < len(prof) and prof[y] > 0:
                    y += 1
                if y - y0 >= 6:
                    lines.append((y0, y))
            y += 1
        # word list = first block of lines; page number = last small line
        if not lines:
            continue
        block = [lines[0]]
        for l in lines[1:]:
            if l[0] - block[-1][1] < 25:
                block.append(l)
            else:
                break
        ya, yb = block[0][0] - 6, block[-1][1] + 6
        crop = reg[max(0, ya):yb]
        bw = np.where(crop < 0.66, 0, 255).astype(np.uint8)
        gray = (np.clip(crop, 0, 1) * 255).astype(np.uint8)
        big = cv2.resize(gray, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
        big = cv2.copyMakeBorder(big, 30, 30, 30, 30, cv2.BORDER_CONSTANT, value=255)
        txt = ocr(big, 6)
        cv2.imwrite(SCRATCH + '/wl_%03d_%02d.png' % (g['k'], g['puzzle']), big)
        # page number: last line block near the bottom
        res[(g['k'], g['puzzle'])] = dict(text=txt, lines=len(block),
                                          box=(x0, ybot + ya, x1, ybot + yb))
        print(g['image'], g['puzzle'], repr(txt))
    pickle.dump(res, open(SCRATCH + '/wordlists.pkl', 'wb'))


if __name__ == '__main__':
    main()
