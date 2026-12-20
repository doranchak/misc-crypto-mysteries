# Cipher 3: find the rule that places the '/' fillers (OP: "had to add slashes to avoid the control character range")
import base64, os
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c3 = open(os.path.join(base, 'results/c3_ciphertext.txt'), encoding='utf-8').read()
S = base64.b64encode(c3.encode('latin-1')).decode()
B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
V = {c: i for i, c in enumerate(B64)}
plus = S.replace('/', '')
plus_core = plus[:-2]   # drop the '8=' tail (padding filler), keep 'funny+'

def bad(b, mode):
    if mode == 'c0': return b < 0x20
    if mode == 'c0+del': return b < 0x20 or b == 0x7f
    if mode == 'c0c1': return b < 0x20 or 0x7f <= b < 0xa0

def first_bad(s, mode):
    """index of the first base64 char whose group decodes to a bad byte; returns (group_start, byte_index)"""
    for g in range(0, len(s) - len(s) % 4, 4):
        v = [V[ch] for ch in s[g:g+4]]
        bs = [(v[0] << 2 | v[1] >> 4) & 255, (v[1] << 4 | v[2] >> 2) & 255, (v[2] << 6 | v[3]) & 255]
        for k, b in enumerate(bs):
            if bad(b, mode): return g, k
    return None

def greedy(s, mode, where):
    s = list(s)
    for it in range(2000):
        r = first_bad(''.join(s), mode)
        if r is None: return ''.join(s)
        g, k = r
        # byte k depends on chars k and k+1 of the group; insert '/' before char (g + k + where)
        s.insert(g + k + where, '/')
    return None

for mode in ('c0', 'c0+del', 'c0c1'):
    for where in (0, 1):
        out = greedy(plus_core, mode, where)
        if out is None:
            print(mode, where, 'no convergence'); continue
        target = S[:-2]
        same = out == target
        # count position agreement of slashes
        sl_o = [i for i, ch in enumerate(out) if ch == '/']
        sl_t = [i for i, ch in enumerate(target) if ch == '/']
        print(f'mode={mode:7s} insert-before=char{"k" if where==0 else "k+1"}: slashes {len(sl_o)} vs OP {len(sl_t)}; identical={same}; '
              f'first mismatch at {next((i for i,(a,b) in enumerate(zip(out,target)) if a!=b), None)}')
