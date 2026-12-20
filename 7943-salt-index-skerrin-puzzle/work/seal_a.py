# Impression A: read the 48x16 voting grid in soundings.png, undo the place permutation and the
# "lying" places, majority-vote the three copies, seal the 32 bytes.
import sys, hashlib, itertools
import numpy as np
from PIL import Image
img = np.array(Image.open(sys.argv[1]).convert('RGB')).astype(int)
H, W, _ = img.shape
vote = (img[:, :, 1] & 1) ^ (img[:, :, 2] & 1)   # green floor xor blue floor: 1 = disagree

def read(cx0=83, cy0=97, sx=37, sy=71, nx=48, ny=16, ox_first_east=True):
    bits = []; margins = []
    for j in range(ny):
        row = []
        for i in range(nx):
            cx, cy = cx0 + sx * i, cy0 + sy * j
            v = vote[cy-3:cy+4, cx-3:cx+4]
            s = int(v.sum()); row.append(1 if s > 24 else 0); margins.append(abs(s - 24.5))
        if j % 2 == 1: row = row[::-1]
        bits += row
    return bits, margins

def seal_bytes(b): return hashlib.sha256(b).hexdigest()[:32].upper()

phys, margins = read()
L = len(phys)
print('bits', L, 'min vote margin', min(margins), 'mean', sum(margins)/len(margins))
logical = [0]*L
for j in range(L):
    b = phys[(37*j + 119) % L]
    if bin(j).count('1') % 2: b ^= 1
    logical[j] = b
t = L // 3
c = [logical[k*t:(k+1)*t] for k in range(3)]
diff = [sum(a != b for a, b in zip(c[x], c[y])) for x, y in [(0,1),(0,2),(1,2)]]
print('copy disagreements (01,02,12):', diff)
maj = [1 if c[0][k] + c[1][k] + c[2][k] >= 2 else 0 for k in range(t)]
data = bytes(int(''.join(map(str, maj[k:k+8])), 2) for k in range(0, t, 8))
print('32 bytes hex:', data.hex())
print('as text:', repr(data))
print('SEAL A:', seal_bytes(data))
