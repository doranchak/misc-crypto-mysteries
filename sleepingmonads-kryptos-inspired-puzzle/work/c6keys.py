import sys, itertools
sys.path.insert(0, '.')
from solved import *
from col import col_decrypt, col_encrypt
from ngram import score
c = CHUNKS[5]
def order(w): return sorted(range(len(w)), key=lambda i: (w[i], i))
def mysz_decrypt(ct, key):
    # Myszkowski: columns with equal key letters are read together row by row
    w = len(key); n = len(ct); rows = -(-n // w)
    cells = [(r, j) for r in range(rows) for j in range(w) if r * w + j < n]
    groups = sorted(set(key))
    seq = []
    for g in groups:
        cols = [j for j in range(w) if key[j] == g]
        seq += [(r, j) for (r, j) in cells if j in cols]
    out = [None] * n
    for k, (r, j) in enumerate(seq): out[r * w + j] = ct[k]
    return ''.join(out)
def mysz_encrypt(pt, key):
    w = len(key); n = len(pt); rows = -(-n // w)
    cells = [(r, j) for r in range(rows) for j in range(w) if r * w + j < n]
    out = ''
    for g in sorted(set(key)):
        cols = [j for j in range(w) if key[j] == g]
        out += ''.join(pt[r * w + j] for (r, j) in cells if j in cols)
    return out
def main():
  pass
if __name__ == '__main__':
 keys = sys.argv[1].split(',')
 ops = []
 for k in keys:
     o = order(k)
     ops += [(k + ':cd', lambda t, o=o: col_decrypt(t, o)), (k + ':ce', lambda t, o=o: col_encrypt(t, o)),
             (k + ':md', lambda t, k=k: mysz_decrypt(t, k)), (k + ':me', lambda t, k=k: mysz_encrypt(t, k))]
 res = []
 depth = int(sys.argv[2])
 for combo in itertools.product(ops, repeat=depth):
     t = c
     for _, f in combo: t = f(t)
     res.append((score(t), [nm for nm, _ in combo], t[:100]))
 res.sort(reverse=True)
 for r in res[:8]: print(round(r[0], 1), r[1], r[2])
