# Cipher 2: crib-driven search for a prefix code mapping plaintext symbols -> bit strings,
# with the bit stream obtained by expanding the Wow!-style run lengths ('.'=1). Prints stats only.
import os, re, sys
sys.setrecursionlimit(100000)
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c = open(os.path.join(base, 'results/c2_ciphertext.txt')).read().strip()
y = open(os.path.join(base, 'private/plaintext_yefim.txt')).read()
VAL = {'.': 1}
for i, ch in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'): VAL.setdefault(ch, i)
def bits_from(c, dotval=1, first='0'):
    out = []; b = first
    for ch in c:
        out.append(b * (VAL[ch] if ch != '.' else dotval))
        b = '1' if b == '0' else '0'
    return ''.join(out)
B = bits_from(c)
variants = {
 'letters': re.sub(r'[^A-Z]', '', y.upper()),
 'letters+space': re.sub(r' +', ' ', re.sub(r'[^A-Z ]', ' ', y.upper().replace('’', ''))).strip(),
 'lower raw': y.lower().replace('\n', ' ').strip(),
 'raw': y.replace('\n', ' ').strip(),
}
MAXL = 14
for name, T in variants.items():
    best = [0]
    nodes = [0]
    def dfs(i, p, code, used):
        nodes[0] += 1
        if nodes[0] > 3_000_000: return False
        if i > best[0]: best[0] = i
        if i == len(T): return p == len(B)
        s = T[i]
        if s in code:
            w = code[s]
            if B.startswith(w, p): return dfs(i + 1, p + len(w), code, used)
            return False
        for L in range(1, MAXL + 1):
            w = B[p:p + L]
            if len(w) < L: break
            # prefix-free check
            if any(w.startswith(u) or u.startswith(w) for u in used): continue
            code[s] = w; used.add(w)
            if dfs(i + 1, p + L, code, used): return True
            del code[s]; used.discard(w)
        return False
    ok = dfs(0, 0, {}, set())
    print(f'{name:15s} full parse={ok} deepest plaintext index reached={best[0]} of {len(T)} nodes={nodes[0]}')
