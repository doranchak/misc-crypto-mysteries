# Locate the 20x17 glyph grid in a cipher image via dark-pixel projection profiles
import sys, numpy as np
from PIL import Image
def find_grid(path, rows=20, cols=17, ymax=1680):
    im = np.asarray(Image.open(path).convert('L')).astype(float)
    dark = im < 110
    dark[ymax:, :] = False
    def bands(prof, thr):
        on = prof > thr; out = []; i = 0
        while i < len(on):
            if on[i]:
                j = i
                while j < len(on) and on[j]: j += 1
                out.append((i, j)); i = j
            else: i += 1
        return out
    rp = dark.sum(1); rb = [b for b in bands(rp, 3) if b[1] - b[0] > 15]
    cp = dark.sum(0); cb = [b for b in bands(cp, 3) if b[1] - b[0] > 8]
    return rb, cb
if __name__ == '__main__':
    rb, cb = find_grid(sys.argv[1])
    print(len(rb), [(a + b) // 2 for a, b in rb])
    print(len(cb), [(a + b) // 2 for a, b in cb])
