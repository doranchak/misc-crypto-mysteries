"""Cipher 24: dictionary keys with several transposition conventions (forward/inverse, irregular columns, reversed)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c24_adfgvx import ct, order, untrans, pair_ioc
def trans(pt, key):
    n = len(key); return ''.join(pt[i::n] for i in order(key))
words = set()
for w in open('/usr/share/dict/words'):
    w = w.strip().upper()
    if 3 <= len(w) <= 25 and w.isalpha(): words.add(w); words.add(''.join(dict.fromkeys(w)))
words |= {'ADFGVX', 'GERMAN', 'NEBEL', 'PAINVIN', 'FRITZNEBEL', 'CPFOURSPACE', 'CPSPACE', 'GOUCHER', 'ADAMGOUCHER', 'TRINITY', 'CAMBRIDGE', 'ENIGMA', 'CIPHER', 'WORLDWARONE', 'FIRSTWORLDWAR', 'GREATWAR'}
res = []; seen = set()
for k in words:
    o = tuple(order(k))
    if o in seen: continue
    seen.add(o)
    for name, s in (('untrans', untrans(ct, k)), ('trans', trans(ct, k)), ('untrans_rev', untrans(ct[::-1], k)), ('untrans_revkey', untrans(ct, k[::-1]))):
        res.append((pair_ioc(s), name, k))
res.sort(reverse=True)
for r in res[:8]: print(round(r[0], 3), r[1], r[2])
