import re, sys
cb = open('../ciphertext.bin', 'rb').read()
raw = open('../sources/toldi_01.wiki', encoding='utf-8').read()
body = raw[raw.index('<poem>') + 6: raw.index('</poem>')]
body = re.sub(r'<ref>.*?</ref>', '', body, flags=re.S)
body = body.replace("'''", '')
body = re.sub(r'^:+', '', body, flags=re.M)
body = re.sub(r'^ +', '', body, flags=re.M)
body = re.sub(r'^(\d+)$', r'\1.', body, flags=re.M)
body = body.strip('\n')
ref = ('TOLDI\nELSŐ ÉNEK\n' + body).replace('\n', '\r\n').encode('utf-8')
open('ref_guess.txt', 'wb').write(ref)
def ok(a, b): return bin(a ^ b).count('1') <= 1
# global alignment (edit distance) with banded DP
n, m = len(ref), len(cb)
INF = 10**9
import numpy as np
D = np.full((n + 1, m + 1), INF, dtype=np.int32)
D[0, :] = np.arange(m + 1); D[:, 0] = np.arange(n + 1)
for i in range(1, n + 1):
    r = ref[i - 1]
    lo = max(1, i - 400); hi = min(m, i + 400)
    for j in range(lo, hi + 1):
        best = D[i - 1, j - 1] + (0 if ok(r, cb[j - 1]) else 1)
        a = D[i - 1, j] + 1
        if a < best: best = a
        a = D[i, j - 1] + 1
        if a < best: best = a
        D[i, j] = best
# best end in cipher = m ; ref may extend beyond -> take min over i of D[i,m]
iend = int(np.argmin(D[:, m]))
print('ref used', iend, 'of', n, 'cost', D[iend, m])
# traceback
i, j = iend, m; ops = []
while i > 0 or j > 0:
    if i > 0 and j > 0 and D[i, j] == D[i - 1, j - 1] + (0 if ok(ref[i - 1], cb[j - 1]) else 1):
        ops.append(('M' if ok(ref[i - 1], cb[j - 1]) else 'S', i - 1, j - 1)); i -= 1; j -= 1
    elif i > 0 and D[i, j] == D[i - 1, j] + 1:
        ops.append(('D', i - 1, None)); i -= 1
    else:
        ops.append(('I', None, j - 1)); j -= 1
ops.reverse()
import pickle; pickle.dump((ref, ops), open('align.pkl', 'wb'))
bad = [o for o in ops if o[0] != 'M']
print(len(bad))
for o in bad[:200]:
    t, i, j = o
    ctx = cb[max(0,(j or 0)-3):(j or 0)+3]
    print(t, i, j, (ref[max(0,i-8):i+8] if i is not None else b'').decode('utf-8','replace').replace('\r\n','|'), hex(cb[j]) if j is not None else '')
