"""Side-by-side review montages: puzzle-page crop | solution-page crop."""
import pickle, cv2, numpy as np
from montage import raw_crop
from extract import SCRATCH


def pairs_montage(items, path, cols=6, cell=96, ctx=0.62):
    """items: list of (pz, r, c, caption)."""
    rows = (len(items) + cols - 1) // cols
    W = 2 * cell + 16
    out = np.full((rows * (cell + 24), cols * W, 3), 255, np.uint8)
    for i, (pz, r, c, cap) in enumerate(items):
        kA = 1 if pz == 1 else pz // 2 + 1
        kB = kA + 18
        y = (i // cols) * (cell + 24); x = (i % cols) * W
        for j, k in enumerate((kA, kB)):
            cr = cv2.resize(raw_crop((k, pz, r, c), ctx=ctx), (cell, cell))
            out[y:y + cell, x + j * cell + 2:x + (j + 1) * cell + 2] = cr
        cv2.putText(out, cap, (x + 2, y + cell + 15), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 200), 1)
    cv2.imwrite(path, out)


if __name__ == '__main__':
    C = pickle.load(open(SCRATCH + '/consensus.pkl', 'rb'))
    items = []
    for pz in sorted(C):
        d = C[pz]
        for r in range(d['R']):
            for c in range(d['K']):
                if d['A'][r][c] != d['B'][r][c]:
                    items.append((pz, r, c, 'P%d %d,%d A%s B%s' % (pz, r, c, d['A'][r][c], d['B'][r][c])))
    print(len(items))
    for i in range(0, len(items), 36):
        pairs_montage(items[i:i + 36], SCRATCH + '/dis_%d.png' % (i // 36))
