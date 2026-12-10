import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ct import CT, KA
from lm import score
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
idx = {'P': {c: i for i, c in enumerate(AZ)}, 'K': {c: i for i, c in enumerate(KA)}}
alph = {'P': AZ, 'K': KA}
# general: C_x = alph_c[ (s_p * p_a + s_k * k_b) ] ; decrypt solves for p
def decrypt(seg, key, ca, pa, kb, mode):
    out = []; j = 0
    for c in seg:
        if not c.isalpha(): out.append(c); continue
        k = idx[kb][key[j % len(key)]]; j += 1
        ci = idx[ca][c]
        if mode == 'vig':   p = (ci - k) % 26        # C = P + K
        elif mode == 'beau': p = (k - ci) % 26       # C = K - P
        else: p = (ci + k) % 26                      # C = P - K (variant beaufort)
        out.append(alph[pa][p])
    return "".join(out)
KEYS = sys.argv[1].split(',')
segs = CT.split('?')[:3]
res = []
for key in KEYS:
    for ca, pa, kb in itertools.product('PK', repeat=3):
        for mode in ('vig', 'beau', 'var'):
            for si, seg in enumerate(segs):
                d = decrypt(seg, key, ca, pa, kb, mode)
                res.append((score(d), si, key, ca + pa + kb, mode))
res.sort(reverse=True)
for r in res[:int(sys.argv[2]) if len(sys.argv) > 2 else 15]:
    print("%.3f seg%d %s %s %s" % r)
