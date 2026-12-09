"""Trace the 9 hand-drawn waveforms on the PostSecret card photo and turn them into bits.

Usage (from the report folder):  /opt/homebrew/bin/python3.11 work/trace.py

1. Ink mask = grey < 110; connected ink strokes are grouped into the 9 rows by their y position
   (no stroke spans two rows, so neighbouring rows cannot leak into each other).
2. Every x column of a row is classed V (vertical edge: ink spans most of the swing),
   H / L (short ink blob above / below that row's fitted mid-line) or '-' (no ink).
3. Edges = centres of V runs.  Between the first rising edge (start bit of character 1, cell 3)
   and the last falling edge (end of character 5's last data cell, cell 51) there must be 49
   cells; the pitch is fitted per row and every run width / pitch is rounded to whole cells.
   An ink-free run between a high and a low level is written '?'.
4. Output: results/traced_bits.txt, results/trace_report.json, and a comparison with
   transcription.txt (the 2021 hand transcription).
"""
import json, os
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
img = np.asarray(Image.open(os.path.join(ROOT, 'source', 'card-front.jpg')).convert('L')).astype(int)
ink = img < 110

# approximate (high_y, low_y) per row, from the ink y-profile
ROWS = [(310, 350), (378, 420), (443, 489), (510, 550), (575, 615),
        (640, 682), (705, 745), (770, 812), (840, 882)]
CENTRES = np.array([(a + b) / 2 for a, b in ROWS])


def row_masks():
    lab, n = ndimage.label(ink, structure=np.ones((3, 3)))
    objs = ndimage.find_objects(lab)
    masks = [np.zeros_like(ink) for _ in ROWS]
    for i, sl in enumerate(objs, 1):
        ys, xs = sl
        h, w = ys.stop - ys.start, xs.stop - xs.start
        if h > 90 or w < 6:          # background / card edge / specks
            continue
        if ys.start < 280 or ys.stop > 915 or xs.start < 95 or xs.stop > 1385:
            continue
        size = (lab[sl] == i).sum()
        if size < 120:
            continue
        cy = (ys.start + ys.stop) / 2
        r = int(np.argmin(abs(CENTRES - cy)))
        masks[r][sl] |= (lab[sl] == i)
    return masks


def classify(mask, r):
    hy, ly = ROWS[r]
    amp = ly - hy
    xs = np.nonzero(mask.any(0))[0]
    x0, x1 = xs.min(), xs.max()
    cols = []
    for x in range(x0, x1 + 1):
        idx = np.nonzero(mask[:, x])[0]
        if len(idx) == 0:
            cols.append(('-', None)); continue
        top, bot = idx.min(), idx.max()
        cols.append(('V' if bot - top > 0.6 * amp else 'h', (top + bot) / 2))
    # fit the mid-line: 2-means on y with a linear trend, a few iterations
    pts = np.array([(x0 + i, c[1]) for i, c in enumerate(cols) if c[0] == 'h'])
    mid = np.polyfit(pts[:, 0], pts[:, 1], 1)
    for _ in range(5):
        m = np.polyval(mid, pts[:, 0])
        hi, lo = pts[pts[:, 1] < m], pts[pts[:, 1] >= m]
        fh, fl = np.polyfit(hi[:, 0], hi[:, 1], 1), np.polyfit(lo[:, 0], lo[:, 1], 1)
        mid = (fh + fl) / 2
    out = []
    for i, (c, y) in enumerate(cols):
        if c == 'h':
            c = 'H' if y < np.polyval(mid, x0 + i) else 'L'
        out.append(c)
    return x0, out, (fh.tolist(), fl.tolist())


def runs(x0, cls):
    """[(class, start_x, end_x)] with V runs kept (they are the edges)"""
    out = []
    for i, c in enumerate(cls):
        x = x0 + i
        if out and out[-1][0] == c:
            out[-1][2] = x
        else:
            out.append([c, x, x])
    # absorb 1-3 px H/L/- slivers that sit inside an edge (ink blobs at corners)
    clean = []
    for k, rr in enumerate(out):
        if rr[0] != 'V' and rr[2] - rr[1] < 3 and 0 < k < len(out) - 1:
            if clean and clean[-1][0] == 'V':
                clean[-1][2] = rr[2]; continue
            rr = ['V', rr[1], rr[2]]
        if clean and clean[-1][0] == rr[0]:
            clean[-1][2] = rr[2]
        else:
            clean.append(list(rr))
    return clean


def decode_row(x0, cls):
    rr = runs(x0, cls)
    # level segments separated by edges; a '-' segment is a gap
    segs, edges = [], []
    for k, (c, a, b) in enumerate(rr):
        if c == 'V':
            edges.append((a + b) / 2)
            segs.append('|')
        else:
            if segs and segs[-1] not in ('|',) and segs[-1][0] == c:
                continue
            segs.append((c, a, b))
    # build list of (level, left_x, right_x) with boundaries at edge centres or gap ends
    levels = []
    cur_left = None
    items = [s for s in segs]
    for i, s in enumerate(items):
        if s == '|':
            continue
        c, a, b = s
        left = (items[i - 1] == '|' and edges[sum(1 for t in items[:i] if t == '|') - 1]) if i > 0 else a
        right = (items[i + 1] == '|' and edges[sum(1 for t in items[:i + 1] if t == '|')]) if i + 1 < len(items) else b
        if i > 0 and items[i - 1] != '|':   # gap directly after a level: boundary at the gap start
            left = a
        if i + 1 < len(items) and items[i + 1] != '|':
            right = b + 1
        levels.append([c, float(left), float(right)])
    # core = from the first rising edge to the last falling edge
    first_hi = next(i for i, l in enumerate(levels) if l[0] == 'H')
    last_hi = max(i for i, l in enumerate(levels) if l[0] == 'H')
    core = levels[first_hi:last_hi + 1]
    span = core[-1][2] - core[0][1]
    pitch = span / 49.0
    bits = ''
    widths = []
    anchors = [(3, round(core[0][1], 1))]          # (cell boundary index, x in photo px)
    cell = 3
    for c, a, b in core:
        n = int(round((b - a) / pitch))
        widths.append(round((b - a) / pitch, 2))
        bits += {'H': '1', 'L': '0', '-': '?'}[c] * n
        cell += n
        anchors.append((cell, round(b, 1)))
    # idle ends: the ink line's own start and end
    anchors = [(round(3 - (core[0][1] - levels[0][1]) / pitch, 2), round(levels[0][1], 1))] + anchors + \
              [(round(cell + (levels[-1][2] - core[-1][2]) / pitch, 2), round(levels[-1][2], 1))]
    return bits, pitch, widths, anchors


def main():
    trans = [l.strip() for l in open(os.path.join(ROOT, 'transcription.txt'))
             if l.strip() and not l.startswith('#')]
    masks = row_masks()
    rep, lines, ok = [], [], 0
    for r in range(9):
        x0, cls, fits = classify(masks[r], r)
        core, pitch, widths, anchors = decode_row(x0, cls)
        line = '000' + core + '0000'
        lines.append(line)
        t = trans[r]
        diffs = [i for i, (a, b) in enumerate(zip(line, t)) if a != b] + \
                ([] if len(line) == len(t) else ['length %d' % len(line)])
        worst = max(abs(w - round(w)) for w in widths)
        rep.append({'row': r + 1, 'pitch_px': round(pitch, 2), 'worst_rounding': round(worst, 2),
                    'traced': line, 'transcribed': t, 'match': not diffs, 'diffs': diffs,
                    'run_widths_in_cells': widths, 'anchors_cell_x': anchors,
                    'high_line_fit': [round(v, 5) for v in fits[0]], 'low_line_fit': [round(v, 5) for v in fits[1]]})
        ok += not diffs
        print(f'row {r+1}: pitch {pitch:5.2f}px  worst rounding {worst:4.2f} cell  '
              f'{"MATCH" if not diffs else "DIFF " + str(diffs)}')
        if diffs:
            print('   traced     ', line)
            print('   transcribed', t)
    print(f'{ok}/9 rows match the 2021 transcription')
    os.makedirs(os.path.join(ROOT, 'results'), exist_ok=True)
    open(os.path.join(ROOT, 'results', 'traced_bits.txt'), 'w').write('\n'.join(lines) + '\n')
    json.dump(rep, open(os.path.join(ROOT, 'results', 'trace_report.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
