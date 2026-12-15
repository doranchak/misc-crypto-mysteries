# How far does the Z340 plaintext opening stay homophonically consistent under candidate readings?
import os
H = os.path.dirname(os.path.abspath(__file__))
rd = lambda p: ''.join(open(p).read().split())
V = {'v1': rd(os.path.join(H, '../results/old_ascii_from_page_2023.txt')),
     'v2': rd(os.path.join(H, '../results/current_ascii_from_page.txt'))}
crib = rd(os.path.join(H, 'data/z340-untransposed-pt.txt'))
def consistent_len(stream, crib, start=0):
    m = {}
    for i, p in enumerate(crib):
        if start + i >= len(stream): return i
        s = stream[start + i]
        if m.setdefault(s, p) != p: return i
    return len(crib)
def z340_untr(c, R=9, C=17, dc=2):
    out = []
    for s0 in (0, R * C):
        r = c0 = 0
        for i in range(R * C):
            out.append(c[s0 + r * C + c0]); r = (r + 1) % R; c0 = (c0 + dc) % C
    return ''.join(out) + c[2 * R * C:]
def readings(c):
    yield 'direct', c
    yield 'reversed', c[::-1]
    for dc in range(1, 17):
        yield 'z340 dc=%d' % dc, z340_untr(c, dc=dc)
    rows = [c[i:i + 17] for i in range(0, 340, 17)]
    yield 'columns', ''.join(''.join(r[j] for r in rows) for j in range(17))
    for p in range(2, 340):
        yield 'period %d' % p, ''.join(c[(p * i) % 340] for i in range(340)) if __import__('math').gcd(p, 340) == 1 else None
for name, c in V.items():
    res = []
    for lab, s in readings(c):
        if s is None: continue
        best = max((consistent_len(s, crib, st), st) for st in range(0, 340 - 20))
        res.append((consistent_len(s, crib, 0), best, lab))
    res.sort(reverse=True)
    print(name, res[:8])
