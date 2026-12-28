"""Challenge 12: apply the riddle secret (BINGO etc.) to the leftover ciphertexts of the Morse layer.
Every combination of: text variant x pre-map x key x Vigenere operation x alphabet x post-map.
Prints the outputs that contain dictionary words covering most of the text."""
import itertools, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
QW = 'QWERTYUIOPASDFGHJKLZXCVBNM'
W = {}
tot = 0
for line in open(os.path.join(HERE, 'data', 'count_1w_top50k.txt')):
    w, c = line.split(); c = int(c); tot += c
    if len(w) >= 3 or w in ('a', 'i', 'an', 'at', 'be', 'by', 'do', 'go', 'he', 'if', 'in', 'is', 'it', 'me', 'my', 'no', 'of', 'on', 'or', 'so', 'to', 'up', 'us', 'we'):
        W[w.upper()] = math.log10(c)

def seg_score(s):
    """best cover by dictionary words, unknown letters cost -3 each; returns score per letter"""
    n = len(s); best = [0.0] + [-1e9] * n
    for i in range(1, n + 1):
        best[i] = best[i - 1] - 3
        for j in range(max(0, i - 15), i):
            w = s[j:i]
            if w in W:
                best[i] = max(best[i], best[j] + W[w] - 9)
    return best[n] / n

alphabets = {'std': A, 'rev': A[::-1], 'qwerty': QW, 'qwerty_rev': QW[::-1]}
maps = {
    'none': lambda t: t,
    'qwdec': lambda t: ''.join(A[QW.index(c)] for c in t),
    'qwenc': lambda t: ''.join(QW[A.index(c)] for c in t),
    'atbash': lambda t: ''.join(A[25 - A.index(c)] for c in t),
}
def vig(t, k, alpha, op):
    o = []
    for i, c in enumerate(t):
        x, y = alpha.index(c), alpha.index(k[i % len(k)])
        z = {'dec': x - y, 'enc': x + y, 'beau': y - x}[op]
        o.append(alpha[z % 26])
    return ''.join(o)
def autokey(t, k, alpha, op):
    o = []; key = list(k)
    for i, c in enumerate(t):
        x, y = alpha.index(c), alpha.index(key[i])
        if op == 'dec':
            p = alpha[(x - y) % 26]; o.append(p); key.append(p)
        else:  # treat as encrypted with ciphertext autokey
            p = alpha[(x - y) % 26]; o.append(p); key.append(c)
    return ''.join(o)

texts = {'w1raw': 'GYKWFOFERYWK', 'clue_raw': 'VCWVXBYNZM',
         'w1+clue_raw': 'GYKWFOFERYWKVCWVXBYNZM'}
keys = ['BINGO', 'OGNIB', 'BLOODRINGWINDLAUGHTERTEAPOT', 'TEAPOTLAUGHTERWINDRINGBLOOD',
        'ENIGMA', 'AMGINE', 'BINGOENIGMA', 'ENIGMABINGO', 'SHESHACH', 'NAGASAKI']
res = []
for (tn, t), rv, (pn, pre), k, op, (an, alpha), (qn, post) in itertools.product(
        texts.items(), (0, 1), maps.items(), keys, ('dec', 'enc', 'beau', 'auto_p', 'auto_c'),
        alphabets.items(), maps.items()):
    x = pre(t[::-1] if rv else t)
    if op.startswith('auto'):
        y = autokey(x, k, alpha, 'dec' if op == 'auto_p' else 'c')
    else:
        y = vig(x, k, alpha, op)
    z = post(y)
    res.append((seg_score(z), tn, rv, pn, k, op, an, qn, z))
res.sort(reverse=True)
for r in res[:25]:
    print(f'{r[0]:6.2f} {r[1]:12s} {"rev" if r[2] else "   "} pre={r[3]:6s} key={r[4]:8.8s} {r[5]:6s} alpha={r[6]:10s} post={r[7]:6s} {r[8]}')
