"""Decode the u/Ptyalin 506-digit number as a Tupper's-formula constant.

Writes results/bitmap.txt (normal axes: y=16 on top, x=0 at left),
results/bitmap_tupper_axes.txt (Tupper/Wikipedia display: both axes reversed),
results/columns.tsv (17-bit value of every column) and results/letters.tsv
(column span of each glyph, found from blank-column gaps).
"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from tupper import bitmap

root = os.path.dirname(here)
k = int(open(os.path.join(root, 'src', 'number.txt')).read().split()[0])
print('digits:', len(str(k)), ' k mod 17 =', k % 17, ' bits(k/17) =', (k // 17).bit_length())
W = 106                       # Tupper's standard plot width
m = k // 17
assert m >> (17 * W) == 0
bm = [[(m >> (x * 17 + y)) & 1 for x in range(W)] for y in range(17)]

def txt(rows):
    return '\n'.join(''.join('#' if b else '.' for b in r) for r in rows) + '\n'

normal = [bm[y] for y in range(16, -1, -1)]               # y up, x right
tupper_axes = [bm[y][::-1] for y in range(17)]            # y down, x left (Wikipedia plot)
open(os.path.join(root, 'results', 'bitmap.txt'), 'w').write(txt(normal))
open(os.path.join(root, 'results', 'bitmap_tupper_axes.txt'), 'w').write(txt(tupper_axes))
print(txt(normal))

cols = [sum(bm[y][x] << y for y in range(17)) for x in range(W)]
with open(os.path.join(root, 'results', 'columns.tsv'), 'w') as f:
    f.write('x\tbits_17x..17x+16\tvalue\n')
    for x, v in enumerate(cols):
        f.write(f'{x}\t{format(v, "017b")[::-1]}\t{v}\n')

# glyph spans
spans, x = [], 0
while x < W:
    if cols[x]:
        s = x
        while x < W and cols[x]:
            x += 1
        spans.append((s, x - 1))
    else:
        x += 1
gaps = [spans[i + 1][0] - spans[i][1] - 1 for i in range(len(spans) - 1)]
print('glyph spans:', spans)
print('gaps:', gaps)
ys = [y for y in range(17) if any(bm[y])]
print('ink rows y =', min(ys), '..', max(ys), ' ink pixels =', sum(map(sum, bm)))
reading = 'BEARLIVES'
with open(os.path.join(root, 'results', 'letters.tsv'), 'w') as f:
    f.write('letter\tx_from\tx_to\twidth\tgap_after\tpixels\n')
    for i, ((a, b), ch) in enumerate(zip(spans, reading)):
        px = sum(bm[y][x] for y in range(17) for x in range(a, b + 1))
        f.write(f'{ch}\t{a}\t{b}\t{b - a + 1}\t{gaps[i] if i < len(gaps) else ""}\t{px}\n')
json.dump({'k': str(k), 'width': W, 'height': 17, 'columns': cols, 'spans': spans, 'gaps': gaps},
          open(os.path.join(root, 'results', 'decode.json'), 'w'), indent=1)
