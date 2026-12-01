import sys
sys.path.insert(0, '.')
from solved import *
from ngram import score
def rot_cw(t, w):
    rows = [t[i:i + w] for i in range(0, len(t), w)]
    return ''.join(rows[r][j] for j in range(w) for r in range(len(rows) - 1, -1, -1) if j < len(rows[r]))
def rot_ccw(t, w):
    rows = [t[i:i + w] for i in range(0, len(t), w)]
    return ''.join(rows[r][j] for j in range(w - 1, -1, -1) for r in range(len(rows)) if j < len(rows[r]))
def inv(f, t, w):
    n = len(t); idx = f(''.join(chr(i) for i in range(n)) if False else list(range(n)), w) if False else None
    perm = f_perm(f, n, w); out = [None] * n
    for k, i in enumerate(perm): out[i] = t[k]
    return ''.join(out)
def f_perm(f, n, w):
    rows = [list(range(i, min(i + w, n))) for i in range(0, n, w)]
    if f is rot_cw: return [rows[r][j] for j in range(w) for r in range(len(rows) - 1, -1, -1) if j < len(rows[r])]
    return [rows[r][j] for j in range(w - 1, -1, -1) for r in range(len(rows)) if j < len(rows[r])]
if __name__ == '__main__':
    c = CHUNKS[int(sys.argv[1])]; n = len(c)
    # sanity: K3-like check on chunk 4
    res = []
    fs = [('cw', rot_cw), ('ccw', rot_ccw)]
    for a, f in fs:
        for w1 in range(2, n // 2):
            s1 = f(c, w1); s1i = inv(f, c, w1)
            for b, g in fs:
                for w2 in range(2, n // 2):
                    for lab, t in (('f', s1), ('i', s1i)):
                        p = g(t, w2); res.append((score(p), a, w1, lab, b, w2, 'f', p[:60]))
                        p = inv(g, t, w2); res.append((score(p), a, w1, lab, b, w2, 'i', p[:60]))
    res.sort(reverse=True)
    for r in res[:8]: print(r)
