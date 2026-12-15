# Scan transposition readings of rows 1-18 for low short-range symbol repeats (cycling-homophone signature)
import os, random, math
H = os.path.dirname(os.path.abspath(__file__))
rd = lambda p: ''.join(open(p).read().split())
V = {'v1': rd(os.path.join(H, '../results/old_ascii_from_page_2023.txt')),
     'v2': rd(os.path.join(H, '../results/current_ascii_from_page.txt')),
     'Z340': rd(os.path.join(H, 'data/z340.txt'))}
def close_repeats(s, d=12):
    last = {}; n = 0
    for i, ch in enumerate(s):
        if ch in last and i - last[ch] <= d: n += 1
        last[ch] = i
    return n
def diag(block, R, C, a, b):
    out = []; r = c = 0
    for i in range(R * C):
        out.append(block[r * C + c]); r = (r + a) % R; c = (c + b) % C
    return ''.join(out)
def readings(block, R, C):
    seen = set()
    for a in range(R):
        for b in range(C):
            # visits all cells iff the step generates Z_R x Z_C
            cells = set(); r = c = 0
            for i in range(R * C): cells.add((r, c)); r = (r + a) % R; c = (c + b) % C
            if len(cells) == R * C:
                s = diag(block, R, C, a, b)
                yield 'diag a=%d b=%d' % (a, b), s
    n = R * C
    for p in range(1, n):
        if math.gcd(p, n) == 1:
            yield 'period %d' % p, ''.join(block[(p * i) % n] for i in range(n))
for k, c in V.items():
    for lab, blk, R in (('rows1-9', c[:153], 9), ('rows10-18', c[153:306], 9), ('rows1-18', c[:306], 18)):
        res = []
        for name, s in readings(blk, R, 17):
            res.append((close_repeats(s), close_repeats(s[::-1]), name))
        null = sorted(close_repeats(''.join(random.sample(blk, len(blk)))) for _ in range(500))
        res.sort()
        print(k, lab, 'null 1%%=%d median=%d' % (null[5], null[250]), 'best:', res[:6])
