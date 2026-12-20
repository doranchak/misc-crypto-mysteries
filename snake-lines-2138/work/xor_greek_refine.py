# Refine the 10-byte XOR key: try per-column candidate pairs, score decoded text by plausible polytonic Greek characters
import sys, itertools, unicodedata
by = open(sys.argv[1], 'rb').read()[:int(sys.argv[2])]
cands = [b'ON', b'YX', b'WV', b'HI', b'IH', b'TU', b'ED', b'23', b'10', b'32']
def good(ch):
    if ch in ' ,.·;:!?—\n': return 2
    try: n = unicodedata.name(ch)
    except ValueError: return -5
    if n.startswith('GREEK SMALL LETTER') or n.startswith('GREEK CAPITAL LETTER'):
        base = n.split(' WITH ')[0]
        if any(x in base for x in ('ARCHAIC', 'DIGAMMA', 'KOPPA', 'SAMPI', 'STIGMA', 'SHO', 'SAN', 'HETA', 'LUNATE', 'SYMBOL', 'YOT', 'DOTTED')): return -3
        return 1
    if 'GREEK' in n: return -2
    return -3
best = []
for combo in itertools.product(*[range(2)] * 10):
    key = bytes(cands[j][combo[j]] for j in range(10))
    s = bytes(c ^ key[i % 10] for i, c in enumerate(by)).decode('utf-8', 'replace')
    sc = sum(good(ch) for ch in s) - 10 * s.count('�')
    best.append((sc, key))
best.sort(reverse=True)
for sc, k in best[:5]: print(sc, k)
