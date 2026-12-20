# Cipher 2: count ALL distinct code tables (non-prefix, distinct codewords, length<=MAXL) that turn the
# letters-only crib into the exact unfolded bit stream. Prints counts and tables only.
import os, re, sys
sys.setrecursionlimit(100000)
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c = open(os.path.join(base, 'results/c2_ciphertext.txt')).read().strip()
y = open(os.path.join(base, 'private/plaintext_yefim.txt')).read()
VAL = {ch: i for i, ch in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ')}
vals = [1 if ch == '.' else VAL[ch] for ch in c]
B = ''.join(('1' if k % 2 == 0 else '0') * v for k, v in enumerate(vals))   # runs alternate, starting with 1s
T = re.sub(r'[^A-Z]', '', y.upper())
MAXL = int(sys.argv[1]) if len(sys.argv) > 1 else 8
sols = []; nodes = [0]
def dfs(i, p, code, used):
    nodes[0] += 1
    if nodes[0] > 50_000_000 or len(sols) > 20: return
    if i == len(T):
        if p == len(B): sols.append(dict(code))
        return
    s = T[i]
    if s in code:
        w = code[s]
        if B.startswith(w, p): dfs(i + 1, p + len(w), code, used)
        return
    for L in range(1, MAXL + 1):
        w = B[p:p + L]
        if len(w) < L or w in used: continue
        code[s] = w; used.add(w)
        dfs(i + 1, p + L, code, used)
        del code[s]; used.discard(w)
dfs(0, 0, {}, set())
print('MAXL', MAXL, 'search nodes', nodes[0], 'solutions', len(sols))
for s in sols:
    print(' '.join(f'{k}={int(v, 2)}' for k, v in sorted(s.items(), key=lambda kv: int(kv[1], 2))))
