# Cipher 2: find common bit strings for repeated plaintext words (letters-only alignment estimate). Bits only.
import os, re, itertools
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c = open(os.path.join(base, 'results/c2_ciphertext.txt')).read().strip()
y = open(os.path.join(base, 'private/plaintext_yefim.txt')).read()
VAL = {}
for i, ch in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'): VAL[ch] = i
vals = [1 if ch == '.' else VAL[ch] for ch in c]
B = ''.join(('0' if k % 2 == 0 else '1') * v for k, v in enumerate(vals))
T = re.sub(r'[^A-Z]', '', y.upper())
ratio = len(B) / len(T)
# anchor with Dudley: letter index of each DUDLEY vs bit idx
dl = [m.start() for m in re.finditer('DUDLEY', T)]
db = [451, 1109, 1417, 1693, 2520, 2542, 3025]
print('Dudley letter idx', dl); print('bit/letter at anchors', [round(b / l, 3) for b, l in zip(db, dl)])
import bisect
def est(li):
    # piecewise-linear interpolation between Dudley anchors
    xs = [0] + dl + [len(T)]; ys = [0] + db + [len(B)]
    k = max(0, min(len(xs) - 2, bisect.bisect_right(xs, li) - 1))
    return ys[k] + (li - xs[k]) * (ys[k + 1] - ys[k]) / (xs[k + 1] - xs[k])
def lcs_multi(word, maxlen=40, tol=25):
    occ = [m.start() for m in re.finditer(word, T)]
    windows = [B[max(0, int(est(o)) - tol): int(est(o + len(word))) + tol] for o in occ]
    best = ''
    w0 = windows[0]
    for L in range(maxlen, 5, -1):
        for s in range(len(w0) - L + 1):
            sub = w0[s:s + L]
            if all(sub in w for w in windows[1:]):
                return sub, len(occ), [w.find(sub) + max(0, int(est(o)) - tol) for w, o in zip(windows, occ)]
    return None, len(occ), None
for word in ['HARRY', 'SCHOOL', 'PIERS', 'WAS', 'AND', 'THE', 'HIS', 'DUDLEY']:
    sub, n, pos = lcs_multi(word)
    print(f'{word:7s} x{n}: longest common bits {sub} len={len(sub) if sub else 0} at {pos}')
