# Apply the 1969 Z340 key (derived from the 2020 solution) to both Zodiac #2 versions
import os, collections
H = os.path.dirname(os.path.abspath(__file__))
rd = lambda p: ''.join(open(p).read().split())
D = os.path.join(H, 'data'); R = os.path.join(H, '..', 'results')
ut, upt = rd(os.path.join(D, 'z340-untransposed.txt')), rd(os.path.join(D, 'z340-untransposed-pt.txt'))
key = {s: p for s, p in zip(ut, upt)}
def untr(c, R_=9, C=17):
    out = []
    for s0 in (0, 153):
        r = c0 = 0
        for i in range(R_ * C):
            out.append(c[s0 + r * C + c0]); r = (r + 1) % R_; c0 = (c0 + 2) % C
    return ''.join(out) + c[306:]
for name in ('old_ascii_from_page_2023.txt', 'current_ascii_from_page.txt'):
    ct = rd(os.path.join(R, name))
    pt = ''.join(key.get(ch, '?') for ch in ct)
    print('==', name, 'missing symbols:', set(ch for ch in ct if ch not in key))
    for i in range(0, 340, 17): print(pt[i:i+17])
    print('untransposed:')
    u = untr(pt)
    for i in range(0, 340, 17): print(u[i:i+17])
