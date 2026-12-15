# Build candidate untransposed streams (Z340 knight's-move reading of two 9x17 blocks + last 2 rows)
import os, sys
H = os.path.dirname(os.path.abspath(__file__))
rd = lambda p: ''.join(open(p).read().split())
V = {'v1': rd(os.path.join(H, '../results/old_ascii_from_page_2023.txt')),
     'v2': rd(os.path.join(H, '../results/current_ascii_from_page.txt'))}
def diag(block, R=9, C=17, a=1, b=2):
    out = []; r = c = 0
    for i in range(R * C):
        out.append(block[r * C + c]); r = (r + a) % R; c = (c + b) % C
    return ''.join(out)
def stream(c, tail_rev=False):
    t = c[306:]
    return diag(c[:153]) + diag(c[153:306]) + (t[::-1] if tail_rev else t)
if __name__ == '__main__':
    out = sys.argv[1]
    for k, c in V.items():
        for lab, s in (('z340', stream(c)), ('z340tr', stream(c, True))):
            open(os.path.join(out, '%s_%s.txt' % (k, lab)), 'w').write(' '.join(str(ord(ch)) for ch in s) + '\n')

# ---- Z340-faithful reading: row-15 copy slip + literal "LIFE IS" cells (row 10, cols 12-17) ----
LIFEIS_CELLS = [(9, c) for c in range(11, 17)]           # 0-based grid cells holding a literal LIFE IS
def unslip_row(row):
    # Z340 section 2, row 6 (grid row 15): drawn row = pure row with cell 3 moved to the end
    return row[:3] + row[16] + row[3:16]
def stream340(c, unslip=True, skip_lifeis=True):
    rows = [c[i:i + 17] for i in range(0, 340, 17)]
    if unslip: rows[14] = unslip_row(rows[14])
    g = ''.join(rows)
    out = []; order = []
    for s0 in (0, 153):
        r = c0 = 0
        for i in range(153):
            cell = (s0 // 17 + r, c0)
            if not (skip_lifeis and s0 == 153 and cell in LIFEIS_CELLS):
                out.append(g[cell[0] * 17 + cell[1]]); order.append(cell)
            r = (r + 1) % 9; c0 = (c0 + 2) % 17
    lifeis = ''.join(g[r * 17 + cc] for r, cc in LIFEIS_CELLS) if skip_lifeis else ''
    tail = g[306:]
    return ''.join(out), lifeis, tail
