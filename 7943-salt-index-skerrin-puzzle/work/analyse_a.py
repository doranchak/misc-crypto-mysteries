# Diagnostics for impression A: vote statistics, copy error structure, and alternative readings
# (each alternative is sealed and compared with the margin prefix E2A9AC).
import sys, hashlib, json
import numpy as np
from PIL import Image
img = np.array(Image.open(sys.argv[1]).convert('RGB')).astype(int)
out = sys.argv[2]
H, W, _ = img.shape
planes = {c: img[:, :, k] & 1 for k, c in enumerate('RGB')}
vote = planes['G'] ^ planes['B']
CX = [83 + 37*i for i in range(48)]; CY = [97 + 71*j for j in range(16)]
counts = np.array([[int(vote[cy-3:cy+4, cx-3:cx+4].sum()) for cx in CX] for cy in CY])
print('vote-count histogram:', dict(zip(*np.unique(counts, return_counts=True))))
# background: same 7x7 statistic at offset centres (between grid points)
bg = [int(vote[cy-3+35:cy+4+35, cx-3+18:cx+4+18].sum()) for cy in CY[:-1] for cx in CX[:-1]]
print('off-grid 7x7 counts: mean %.2f min %d max %d' % (np.mean(bg), min(bg), max(bg)))
print('global G^B LSB mean %.4f; R LSB mean %.4f' % (vote.mean(), planes['R'].mean()))
# is the 7x7 pane uniform, or noisy?
def seal(b): return hashlib.sha256(b).hexdigest()[:32].upper()
def grid_bits(order='ox'):
    bits = []
    for j in range(16):
        row = [1 if counts[j, i] > 24 else 0 for i in range(48)]
        if order == 'ox' and j % 2: row = row[::-1]
        bits += row
    return bits
def decode(phys, a=37, b=119, lie=True):
    L = len(phys); lg = []
    for j in range(L):
        x = phys[(a*j + b) % L]
        if lie and bin(j).count('1') % 2: x ^= 1
        lg.append(x)
    return lg
def vote3(lg):
    t = len(lg)//3; c = [lg[k*t:(k+1)*t] for k in range(3)]
    m = [1 if c[0][k]+c[1][k]+c[2][k] >= 2 else 0 for k in range(t)]
    return c, m
def tobytes(m): return bytes(int(''.join(map(str, m[k:k+8])), 2) for k in range(0, len(m), 8))
phys = grid_bits()
lg = decode(phys); c, m = vote3(lg); data = tobytes(m)
print('SEAL A', seal(data), data.hex())
errs = [set(k for k in range(256) if c[x][k] != m[k]) for x in range(3)]
print('errors per copy vs majority:', [len(e) for e in errs], 'pairwise overlaps:', [len(errs[0]&errs[1]), len(errs[0]&errs[2]), len(errs[1]&errs[2])])
print('positions where all three copies agree:', 256 - len(errs[0]|errs[1]|errs[2]))
alts = {
 'as specified': seal(data),
 'no boustrophedon (all rows west to east)': seal(tobytes(vote3(decode(grid_bits('plain')))[1])),
 'no lie flips': seal(tobytes(vote3(decode(phys, lie=False))[1])),
 'no permutation (j -> j)': seal(tobytes(vote3(decode(phys, 1, 0))[1])),
 'inverse permutation': None,
 'majority of the first copy only': seal(tobytes(c[0])),
}
# inverse: logical j sits at physical p where j = 37p+119
L = 768; inv = [0]*L
for j in range(L): inv[(37*j+119) % L] = j
lgi = []
for p in range(L):
    x = phys[inv[p]] if False else phys[(pow(37, -1, L)*(p-119)) % L]
    if bin(p).count('1') % 2: x ^= 1
    lgi.append(x)
alts['inverse permutation'] = seal(tobytes(vote3(lgi)[1]))
for k, v in alts.items(): print('%-45s %s %s' % (k, v, 'MATCH' if v.startswith('E2A9AC') else ''))
json.dump({'counts': counts.tolist(), 'phys': phys, 'logical': lg, 'majority': m, 'bytes_hex': data.hex(),
           'errors': [sorted(e) for e in errs], 'alternatives': alts}, open(out + '/impression_a.json', 'w'))
# vote map picture for the report
vis = (vote * 255).astype(np.uint8)
Image.fromarray(vis).save(out + '/vote_plane_full.png')
