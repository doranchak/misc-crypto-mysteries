"""Analysis-by-synthesis reader: refine the automatic reading by re-drawing.

Start from the levels (read_paths.py) and line types (read_types.py).  For every colour/glyph cell try
all 64 (mid level, end level, line type) values, re-draw the neighbourhood with the generator port
(render.py) and keep the value whose drawing matches the image best (sum of |RGB difference|).
Repeat until nothing changes.  This uses only the image and the generator, not any guessed plaintext.
Usage: python3.11 -I abs_reader.py <image> <paths.json> <types.json> <out_state.json>
"""
import sys, json, copy
from multiprocessing import Pool
import numpy as np
from PIL import Image

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import render as R           # noqa: E402
from decode_levels import glyph_levels  # noqa: E402

OFFY = 1.0     # the Reddit image is shifted 1 px down relative to the generator's coordinates
IMG = None
POS = None


def windows(g, ng):
    """list of (glyphs to draw, box) whose pixels depend on cell g"""
    gx, gy, ep = POS[g]
    out = []
    first = [k for k in (g - 1, g) if k >= 0 and POS[k][1] == gy]
    if g + 1 < ng and POS[g + 1][1] == gy:
        out.append((first + [g + 1], (gx - 8, gy - 8, gx + 68, gy + 84)))
    else:
        out.append((first, (gx - 8, gy - 8, gx + 48, gy + 84)))
        if g + 1 < ng:
            nx, ny, _ = POS[g + 1]
            nxt = [g + 1]
            out.append((nxt, (nx - 8, ny - 8, nx + 28, ny + 84)))
    return out


def cost(state, g, ng):
    tot = 0.0
    for glyphs, (x0, y0, x1, y1) in windows(g, ng):
        x0, x1 = max(0, x0), min(IMG.shape[1], x1)
        y1 = min(IMG.shape[0] - 1, y1)
        ren = R.render_window(state, glyphs, POS, (x0, y0 - OFFY, x1, y1 - OFFY))
        obs = IMG[y0:y1, x0:x1]
        tot += float(np.abs(obs - ren[:obs.shape[0], :obs.shape[1]]).sum())
    return tot


def refine_cells(args):
    state, cells, ng = args
    changes = []
    for c, g in cells:
        cur = (state['mid'][c][g], state['end'][c][g], state['typ'][c][g])
        best, bestv, costs = None, None, {}
        for m in range(4):
            for e in range(4):
                for t in range(4):
                    state['mid'][c][g], state['end'][c][g], state['typ'][c][g] = m, e, t
                    v = cost(state, g, ng)
                    costs[(m, e, t)] = v
                    if bestv is None or v < bestv:
                        best, bestv = (m, e, t), v
        state['mid'][c][g], state['end'][c][g], state['typ'][c][g] = best
        srt = sorted(costs.values())
        changes.append((c, g, cur, best, srt[1] - srt[0]))
    return changes


def init(img_path):
    global IMG, POS
    IMG = np.array(Image.open(img_path).convert('RGB')).astype(np.float32)
    POS = R.layout(244)


def main(img_path, paths_path, types_path, out):
    init(img_path)
    d = json.load(open(paths_path))
    gl = glyph_levels(d)
    ty = json.load(open(types_path))
    ng = len(gl['R'])
    state = {'mid': [[gl[c][g][0] for g in range(ng)] for c in R.COLS],
             'end': [[gl[c][g][1] for g in range(ng)] for c in R.COLS],
             'typ': [list(ty[c]) for c in R.COLS]}
    margins = {}
    for it in range(4):
        # split glyphs into interleaved blocks so parallel workers never touch neighbouring glyphs
        nchanged = 0
        for phase in range(3):
            jobs = []
            gs = [g for g in range(ng) if g % 3 == phase]
            chunks = [gs[i::8] for i in range(8)]
            for ch in chunks:
                cells = [(c, g) for g in ch for c in range(4)]
                jobs.append((copy.deepcopy(state), cells, ng))
            with Pool(8, initializer=init, initargs=(img_path,)) as p:
                res = p.map(refine_cells, jobs)
            for changes in res:
                for c, g, cur, best, marg in changes:
                    if tuple(best) != tuple(cur):
                        nchanged += 1
                    state['mid'][c][g], state['end'][c][g], state['typ'][c][g] = best
                    margins[(c, g)] = marg
        print('pass', it, 'changed cells', nchanged, flush=True)
        if nchanged == 0:
            break
    json.dump({'state': state, 'margin': {f'{c},{g}': m for (c, g), m in margins.items()}}, open(out, 'w'))
    txt = R.decode(state)
    open(out.replace('.json', '_text.txt'), 'w').write(txt)
    print(txt)


if __name__ == '__main__':
    main(*sys.argv[1:5])
