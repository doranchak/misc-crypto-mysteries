"""Cipher 19: 12-trit blocks with erasures. Test whether intact blocks lie in a 6-dim ternary linear code
(extended ternary Golay [12,6,6]), then fill erasures by solving within the code."""
import sys, os, re, itertools, numpy as np
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
t = open(B+'/src/puzzles/19.txt').read().split('=== COMMENTS')[0]
blocks = re.findall(r'[012*]{12}', t[t.index('212012020212'):])
open(B+'/src/ct/19.txt', 'w').write(' '.join(blocks)+'\n')
print(len(blocks), 'blocks', sum('*' in b for b in blocks), 'corrupted')
intact = [b for b in blocks if '*' not in b]
M = np.array([[int(c) for c in b] for b in intact]) % 3
def rref3(M):
    M = M.copy() % 3; r = 0; piv = []
    for c in range(M.shape[1]):
        p = next((i for i in range(r, M.shape[0]) if M[i, c]), None)
        if p is None: continue
        M[[r, p]] = M[[p, r]]; M[r] = (M[r] * (1 if M[r, c] == 1 else 2)) % 3
        for i in range(M.shape[0]):
            if i != r and M[i, c]: M[i] = (M[i] - M[i, c]*M[r]) % 3
        piv.append(c); r += 1
    return M[:r], piv
G, piv = rref3(M); print('rank of intact blocks:', len(G), 'pivots', piv)
print(G)
code = {}
for info in itertools.product(range(3), repeat=6):
    cw = tuple((np.array(info) @ G) % 3); code[cw] = info
decoded = []
for b in blocks:
    cands = [info for cw, info in code.items() if all(c == '*' or int(c) == x for c, x in zip(b, cw))]
    decoded.append(cands)
print('ambiguous:', sum(len(c) != 1 for c in decoded))
AL = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ'
for order_name, f in (('msb', lambda i: sum(d*3**(5-k) for k, d in enumerate(i))), ('lsb', lambda i: sum(d*3**k for k, d in enumerate(i)))):
    for mapping in ('27', '3trits'):
        s = ''
        for c in decoded:
            if len(c) != 1: s += '??'; continue
            i = c[0]
            if mapping == '27':
                v = f(i); s += AL[v // 27] + AL[v % 27]
            else:
                s += AL[i[0]*9+i[1]*3+i[2]] + AL[i[3]*9+i[4]*3+i[5]]
        print(order_name, mapping, s[:120])
out = ''
for c in decoded:
    if len(c) != 1: out += '[' + '|'.join(AL[i[0]*9+i[1]*3+i[2]] + AL[i[3]*9+i[4]*3+i[5]] for i in c) + ']'; continue
    i = c[0]; out += AL[i[0]*9+i[1]*3+i[2]] + AL[i[3]*9+i[4]*3+i[5]]
print(out); open(B+'/results/19_plain.txt', 'w').write(out+'\n')
# blocks with no exact match: nearest codeword on the legible positions
for k, c in enumerate(decoded):
    if len(c) == 0:
        b = blocks[k]
        dist = sorted((sum(ch != '*' and int(ch) != x for ch, x in zip(b, cw)), info) for cw, info in code.items())
        print('block', k, b, 'nearest:', [(d, AL[i[0]*9+i[1]*3+i[2]] + AL[i[3]*9+i[4]*3+i[5]]) for d, i in dist[:3]])
