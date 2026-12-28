"""Read the line type (0 solid, 1 double, 2 dashed, 3 dotted) of every colour/glyph by template matching.

For each colour and glyph the two segments (start->mid, mid->end) found by read_paths.py are re-drawn
with each of the 4 line types exactly as the generator draws them (geometry from
src/khanacademy/glyph_line_encoding_ka.js), at 4x supersampling, and compared with the pixels of
that colour in the image.  Pixels covered by another colour (drawn on top) are ignored.
Usage: python3.11 -I read_types.py <image> <paths.json> <types_out.json>
"""
import sys, json, math
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from read_paths import PAL, COLS, classify, X0, DX, DY  # noqa: E402

T = 5.0     # thickness
SS = 4      # supersampling


def draw_seg(dr, x1, y1, x2, y2, typ, offx, offy, dot_half):
    def L(ax, ay, bx, by, w):
        dr.line([((ax - offx) * SS, (ay - offy) * SS), ((bx - offx) * SS, (by - offy) * SS)], fill=255, width=max(1, int(round(w * SS))))

    def P(ax, ay, w):
        r = w / 2 * SS
        cx, cy = (ax - offx) * SS, (ay - offy) * SS
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)

    dx, dy = x2 - x1, y2 - y1
    mag = math.hypot(dx, dy)
    if typ == 0:
        L(x1, y1, x2, y2, T)
    elif typ == 1:
        nx, ny = dy / mag, -dx / mag          # diff.rotate(-HALF_PI)
        o = T * 0.666
        L(x1 + nx * o, y1 + ny * o, x2 + nx * o, y2 + ny * o, T * 0.5)
        L(x1 - nx * o, y1 - ny * o, x2 - nx * o, y2 - ny * o, T * 0.5)
    elif typ == 2:
        n = math.ceil(mag / (T * 2.6))
        for i in range(n):
            sx, sy = x1 + dx * i / n, y1 + dy * i / n
            L(sx, sy, sx + dx / n * 0.65, sy + dy / n * 0.65, T)
    elif typ == 3:
        n = math.ceil(mag / (T * 1.45))
        i = 0.5 if dot_half else 0.0
        while i < n:
            P(x1 + dx * i / n, y1 + dy * i / n, T * 0.9)
            i += 1


def template(pts, typ, box, dot_half):
    x0, y0, x1, y1 = box
    im = Image.new('L', ((x1 - x0) * SS, (y1 - y0) * SS), 0)
    dr = ImageDraw.Draw(im)
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        draw_seg(dr, ax, ay, bx, by, typ, x0 - 0.5, y0 - 0.5, dot_half)
    a = np.array(im.resize((x1 - x0, y1 - y0), Image.BOX)) / 255.0
    return a


def main(img_path, paths_path, out):
    img = np.array(Image.open(img_path).convert('RGB'))
    lab, names = classify(img)
    d = json.load(open(paths_path))
    rows = d['rows']
    types = {c: [] for c in COLS}
    scores = {c: [] for c in COLS}
    for c in COLS:
        own = lab == names.index(c)
        blk = lab == names.index('K')
        lv = d['paths'][c]['levels']
        i = 0
        for r, (y0, nmax) in enumerate(rows):
            row = lv[i:i + nmax + 1]
            i += nmax + 1
            for g in range(nmax // 2):
                xs = [X0 + DX * (2 * g + j) for j in range(3)]
                ys = [y0 + DY * row[2 * g + j] for j in range(3)]
                pts = list(zip(xs, ys))
                box = (xs[0] - 7, min(ys) - 7, xs[2] + 8, max(ys) + 8)
                O = own[box[1]:box[3], box[0]:box[2]].astype(float)
                K = blk[box[1]:box[3], box[0]:box[2]].astype(float)
                valid = (O + K) > 0
                # mask out the joint discs (same for every type)
                yy, xx = np.mgrid[box[1]:box[3], box[0]:box[2]]
                for (px, py) in pts:
                    valid &= (xx - px) ** 2 + (yy - py) ** 2 > 6.5 ** 2
                sc = []
                for typ in range(4):
                    best = -1e9
                    for half in ([False, True] if typ == 3 else [False]):
                        tp = template(pts, typ, box, half)
                        # agreement: predicted coverage vs observed own colour, on valid pixels
                        s = -np.abs(tp - O)[valid].sum()
                        best = max(best, s)
                    sc.append(best)
                sc = np.array(sc)
                t = int(sc.argmax())
                srt = np.sort(sc)
                types[c].append(t)
                scores[c].append(float(srt[-1] - srt[-2]))
    json.dump(types, open(out, 'w'))
    json.dump(scores, open(out.replace('.json', '_margin.json'), 'w'))
    for c in COLS:
        m = np.array(scores[c])
        print(c, ''.join(map(str, types[c][:60])), 'low-margin (<2):', int((m < 2).sum()))


if __name__ == '__main__':
    main(*sys.argv[1:4])
