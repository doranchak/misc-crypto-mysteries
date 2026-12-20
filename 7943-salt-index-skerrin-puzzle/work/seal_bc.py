# Surveys B (Rain) and C (Spindles), chained from seal A.
import sys, hashlib, re
D = sys.argv[1]
def seal_text(s): return hashlib.sha256(s.encode('ascii')).hexdigest()[:32].upper()
SEAL_A = 'E2A9AC01790F41333E3BBB5F0AF5BDA6'

# ---- B: Rain
txt = open(D + '/B-Rain.txt').read()
hexs = re.search(r'OBSERVATIONS\s+([0-9a-fA-F]+)', txt).group(1)
ring = bytes.fromhex(hexs); N = len(ring)
def rain(K, idx_is_position=True):
    out = []
    for n, start in enumerate(range(0, N, 9)):
        i = start if idx_is_position else n
        w = 41 + (K + i) % 149
        win = sorted(ring[(start + k) % N] for k in range(w))
        med = win[(w - 1) // 2]
        out += [med, sum(abs(x - med) for x in win)]
    return ','.join(map(str, out))
KB = int(SEAL_A[:8], 16)
print('ring bytes', N, 'KB', KB)
for mode in (True, False):
    s = rain(KB, mode); print('B start-is-position' if mode else 'B start-is-index', seal_text(s), len(s))
SEAL_B = seal_text(rain(KB, True))
print('SEAL B', SEAL_B)
open(sys.argv[2] + '/B_string.txt', 'w').write(rain(KB, True))

# ---- C: Spindles
lines = open(D + '/C-Spindles.txt').read().split('OBSERVATIONS')[1].strip().split('\n')
strokes_bin = lines[0].strip(); perm = list(map(int, lines[1].split()))
M = len(perm)
print('perm size', M, 'is permutation', sorted(perm) == list(range(M)), 'first line', strokes_bin, len(strokes_bin))
KC = int(SEAL_B[:8], 16)
def spindle(K, strokes, perm):
    # power of permutation: perm^strokes via cycle decomposition
    M = len(perm); seen = [False]*M; dest = [0]*M
    for s in range(M):
        if seen[s]: continue
        cyc = []; x = s
        while not seen[x]: seen[x] = True; cyc.append(x); x = perm[x]
        L = len(cyc)
        for k, x in enumerate(cyc): dest[x] = cyc[(k + strokes) % L]
    starts = [(K + q*q) % M for q in range(1, 65)]
    return ','.join(str(dest[s]) for s in starts)
for name, n in [('binary', int(strokes_bin, 2)), ('decimal', int(strokes_bin))]:
    s = spindle(KC, n + KC, perm)
    print('C strokes as', name, seal_text(s))
SEAL_C = seal_text(spindle(KC, int(strokes_bin) + KC, perm))
open(sys.argv[2] + "/C_string.txt", "w").write(spindle(KC, int(strokes_bin) + KC, perm))
print('SEAL C', SEAL_C)
