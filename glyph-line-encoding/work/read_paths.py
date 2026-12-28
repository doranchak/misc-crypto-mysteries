"""Read the four colour paths (node levels) out of the Reddit image with a Viterbi search.

Geometry comes from the generator source (src/khanacademy/glyph_line_encoding_ka.js):
  translate(20, 40); glyph width 2*xSize = 40; nodes every 20 px; 4 levels every 25 px;
  rows every ySize + lineSpacing = 110 px.
Usage: python3.11 -I read_paths.py <image> <out.json>
"""
import sys, json
import numpy as np
from PIL import Image

PAL = {  # colours as they appear in the (webp) image
    'K': (0, 0, 0),
    'R': (245, 55, 5),
    'B': (40, 115, 240),
    'Y': (245, 245, 15),
    'G': (15, 210, 35),
}
COLS = ['R', 'B', 'Y', 'G']          # colour index 0..3 = character position in each group of 4
X0, Y0, DX, DY, ROWH = 20, 40, 20, 25, 110


def classify(img):
    a = img.astype(float)
    names = list(PAL)
    d = np.stack([((a - np.array(PAL[n])) ** 2).sum(-1) for n in names], -1)
    lab = d.argmin(-1)
    return lab, names


def main(path, out):
    img = np.array(Image.open(path).convert('RGB'))
    H, W = img.shape[:2]
    lab, names = classify(img)
    masks = {n: (lab == names.index(n)) for n in names}
    black = masks['K']

    def win(m, x, y, r):
        x, y = int(round(x)), int(round(y))
        return m[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1]

    # how many rows / nodes: find extent of non-black per row band
    nrows = (H - Y0) // ROWH + 1
    rows = []
    for r in range(nrows):
        y0 = Y0 + ROWH * r
        band = ~black[max(0, y0 - 8):y0 + 3 * DY + 8, :]
        if band.sum() < 50:
            break
        xs = np.where(band.any(0))[0]
        last_node = int(round((xs.max() - 4 - X0) / DX))
        rows.append((y0, last_node))
    print('rows', [(y, n) for y, n in rows])

    # global node list
    nodes = []  # (row, k, x, y0)
    for r, (y0, nmax) in enumerate(rows):
        for k in range(nmax + 1):
            if r > 0 and k == 0:
                pass
            nodes.append((r, k, X0 + DX * k, y0))

    def node_score(c, x, y):
        m = masks[c]
        w = win(m, x, y, 3)
        bk = win(black, x, y, 3)
        return 4.0 * w.mean() - 4.0 * bk.mean()

    def seg_score(c, x1, y1, x2, y2):
        m = masks[c]
        s = 0.0
        ts = np.linspace(0.22, 0.78, 15)
        for t in ts:
            x = x1 + (x2 - x1) * t
            y = y1 + (y2 - y1) * t
            w = win(m, x, y, 3)
            if w.any():
                s += 1.0
            elif win(black, x, y, 2).all():
                s -= 1.5
        return s / len(ts) * 6

    result = {}
    for ci, c in enumerate(COLS):
        # Viterbi over nodes; segments only between consecutive nodes in the same row;
        # across row wrap the level carries over (end of row r == start of row r+1)
        N = len(nodes)
        INF = -1e9
        V = np.full((N, 4), INF)
        bp = np.zeros((N, 4), int)
        for L in range(4):
            r, k, x, y0 = nodes[0]
            V[0, L] = node_score(c, x, y0 + DY * L) + (0 if L == ci else -1e6)
        for i in range(1, N):
            r, k, x, y0 = nodes[i]
            pr, pk, px, py0 = nodes[i - 1]
            for L in range(4):
                ns = node_score(c, x, y0 + DY * L)
                best, arg = INF, 0
                for Lp in range(4):
                    if pr == r:
                        e = seg_score(c, px, py0 + DY * Lp, x, y0 + DY * L)
                    else:
                        e = 0.0 if Lp == L else -1e6   # wrap: same level
                    v = V[i - 1, Lp] + e
                    if v > best:
                        best, arg = v, Lp
                V[i, L] = best + ns
                bp[i, L] = arg
        L = int(V[-1].argmax())
        path = [0] * N
        for i in range(N - 1, -1, -1):
            path[i] = L
            L = int(bp[i, L])
        # per-node confidence: margin of node score
        conf = []
        for i, (r, k, x, y0) in enumerate(nodes):
            sc = [node_score(c, x, y0 + DY * l) for l in range(4)]
            conf.append(float(round(sc[path[i]] - max(s for l, s in enumerate(sc) if l != path[i]), 2)))
        result[c] = {'levels': path, 'node_conf': conf}
    json.dump({'rows': rows, 'nodes': nodes, 'paths': result}, open(out, 'w'))
    for c in COLS:
        lv = result[c]['levels']
        low = sum(1 for v in result[c]['node_conf'] if v < 1)
        print(c, ''.join(map(str, lv[:60])), 'low-conf nodes:', low)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
