# Cipher 2: what do run-length statistics of a real Huffman stream of this plaintext look like? (stats only)
import os, re, heapq, itertools
from collections import Counter
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
y = open(os.path.join(base, 'private/plaintext_yefim.txt')).read()
def huffman(text, flip=False):
    c = Counter(text); cnt = itertools.count()
    h = [(v, next(cnt), {s: ''}) for s, v in c.items()]
    heapq.heapify(h)
    while len(h) > 1:
        a = heapq.heappop(h); b = heapq.heappop(h)
        d = {s: ('1' if flip else '0') + w for s, w in a[2].items()}
        d.update({s: ('0' if flip else '1') + w for s, w in b[2].items()})
        heapq.heappush(h, (a[0] + b[0], next(cnt), d))
    return h[0][2]
for name, T in (('letters', re.sub(r'[^A-Z]', '', y.upper())),
                ('letters+space', re.sub(r' +', ' ', re.sub(r'[^A-Z ]', ' ', y.upper().replace('’', ''))).strip())):
    for flip in (False, True):
        code = huffman(T, flip)
        B = ''.join(code[s] for s in T)
        runs = [(k, len(list(g))) for k, g in itertools.groupby(B)]
        z = Counter(l for k, l in runs if k == '0'); o = Counter(l for k, l in runs if k == '1')
        print(name, 'flip', flip, 'bits', len(B), 'runs', len(runs), 'zero-runs', sorted(z.items()), 'one-runs', sorted(o.items()))
