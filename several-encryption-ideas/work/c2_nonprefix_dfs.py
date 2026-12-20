# Cipher 2: letters-only crib DFS allowing NON-prefix codes (Morse-like); codes must be distinct.
# Prints the code table only (no plaintext).
import os, re, sys
sys.setrecursionlimit(100000)
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c = open(os.path.join(base, 'results/c2_ciphertext.txt')).read().strip()
y = open(os.path.join(base, 'private/plaintext_yefim.txt')).read()
VAL = {}
for i, ch in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'): VAL[ch] = i
vals = [1 if ch == '.' else VAL[ch] for ch in c]
B = ''.join(('0' if k % 2 == 0 else '1') * v for k, v in enumerate(vals))
T = re.sub(r'[^A-Z]', '', y.upper())
MAXL = int(sys.argv[1]) if len(sys.argv) > 1 else 7
nodes = [0]; best = [0]
def dfs(i, p, code, used):
    nodes[0] += 1
    if nodes[0] > 20_000_000: return None
    if i > best[0]: best[0] = i
    if i == len(T): return dict(code) if p == len(B) else None
    s = T[i]
    if s in code:
        w = code[s]
        return dfs(i + 1, p + len(w), code, used) if B.startswith(w, p) else None
    for L in range(1, MAXL + 1):
        w = B[p:p + L]
        if len(w) < L or w in used: continue
        code[s] = w; used.add(w)
        r = dfs(i + 1, p + L, code, used)
        if r: return r
        del code[s]; used.discard(w)
    return None
r = dfs(0, 0, {}, set())
print('MAXL', MAXL, 'nodes', nodes[0], 'deepest letter index', best[0], 'of', len(T))
if r:
    for k in sorted(r, key=lambda k: (len(r[k]), r[k])): print(k, r[k])
