"""Slip-decoder readings of the last 18 (and the last 17) and free-key hill-climb results -> results/"""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z408lib import *
from slipdec import decode
import lm
out = {}
for txt, name in ((LASTP, '18'), (LASTP[1:], '17')):
    r = decode(txt, 6)
    out[name] = [[k, [v[0], v[1], ''.join('·' if a == b else b for a, b in zip(txt, v[2]))]] for k, v in sorted(r.items())]
json.dump(out, open(os.path.join(HERE, 'results', 'slipdec_target.json'), 'w'))
order = []
for s in LAST:
    if s not in order: order.append(s)
inp = ' '.join(str(order.index(s)) for s in LAST) + '\n' + ' '.join(['*'] * len(order)) + '\n'
lm.build()
fk = {}
for name, d in (('hom', '0'), ('simple', '1')):
    o = subprocess.run([lm.BIN, 'sa', lm.NG5, lm.DICT2, '10', '200000', '60', '7', '25', '12', '0.3', d], input=inp, capture_output=True, text=True).stdout
    fk[name] = [[float(l.split(' ')[0]), l.split(' ', 4)[4]] for l in o.strip().split('\n')]
json.dump(fk, open(os.path.join(HERE, 'results', 'freekey.json'), 'w'))
print(out); print(fk['hom'][:3], fk['simple'][:3])
