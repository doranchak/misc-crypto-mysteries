"""Decode a Tupper self-referential-formula constant k into its 17-row bitmap.

Pixel (x, y) with 0 <= x, 0 <= y < 17 is set iff bit 17*x + y of k/17 is 1
(Tupper 2001: 1/2 < floor(mod(floor(y/17) * 2^(-17*floor(x) - mod(floor(y),17)), 2)),
plotted for k <= y < k+17).  Rows are printed with y=16 at the top, x increasing
left->right ("raw"); Tupper's published plot draws the x axis reversed ("mirror").
"""
import sys

def bitmap(k, h=17):
    assert k % h == 0, "k must be a multiple of 17"
    m = k // h
    w = (m.bit_length() + h - 1) // h
    return [[(m >> (x * h + y)) & 1 for x in range(w)] for y in range(h)]

def show(bm, mirror=False, on='#', off='.'):
    out = []
    for row in reversed(bm):
        r = row[::-1] if mirror else row
        out.append(''.join(on if b else off for b in r))
    return '\n'.join(out)

if __name__ == '__main__':
    k = int(open(sys.argv[1]).read().split()[0])
    mirror = len(sys.argv) > 2 and sys.argv[2] == 'mirror'
    print('digits', len(str(k)), 'k mod 17 =', k % 17)
    print(show(bitmap(k), mirror))
