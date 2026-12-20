# Boustrophedon at bit level: reversed rows also reverse channel order; plus per-row bit reversal
import sys, numpy as np, itertools
from PIL import Image
B = np.array(Image.open(sys.argv[1])).astype(int)
T = int(sys.argv[2]) if len(sys.argv) > 2 else 200
H, W, _ = B.shape
mask = B.min(2) >= T
res = []
for perm in itertools.permutations(range(3)):
    for revch in (False, True):
        for odd_rev in (1, 0):
            bits = []
            for y in range(69, 112):
                xs = np.nonzero(mask[y])[0]
                rb = (B[y, xs][:, perm] & 1).reshape(-1)
                if y % 2 == odd_rev:
                    rb = rb[::-1] if revch else (B[y, xs[::-1]][:, perm] & 1).reshape(-1)
                bits.extend(rb.tolist())
            bits = np.array(bits[:4766])
            for off in range(8):
                for msb in (True, False):
                    b = bits[off:]; n = len(b) // 8 * 8
                    w = (1 << np.arange(7, -1, -1)) if msb else (1 << np.arange(8))
                    by = (b[:n].reshape(-1, 8) * w).sum(1).astype(np.uint8)
                    pr = ((by >= 32) & (by < 127)).mean()
                    u = by.tobytes().decode('utf-8', 'replace').count('�') / len(by)
                    res.append((round(pr, 3), round(1 - u, 3), ''.join('RGB'[p] for p in perm), revch, odd_rev, off, msb))
res.sort(reverse=True)
for r in res[:6]: print(r)
