"""langrail.py: per line, rail fence (2..12 rails, all offsets, spaces kept, optional padding) scored by the share of
letters in words that are (anagrams of) words of a given language list.  usage: langrail.py LANG '["l1",...]' [top]"""
import sys, os, json, re, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import rail_decrypt
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
lang = sys.argv[1]
fn = os.path.join(D, '%s_50k.txt' % lang) if lang != 'en' else os.path.join(D, 'count_1w_top50k.txt')
WL = [l.split()[0].upper() for l in open(fn, encoding='utf-8')][:30000]
EX = set(WL); ANA = set(''.join(sorted(w)) for w in WL if len(w) > 1 or w in ('A', 'I', 'O', 'Y', 'E', 'À', 'É'))
def sc(d):
    ws = [w for w in re.split(r'[^\w]+', d.upper()) if w]
    tot = sum(len(w) for w in ws) or 1
    a = sum(len(w) for w in ws if ''.join(sorted(w)) in ANA) / tot
    e = sum(len(w) for w in ws if w in EX) / tot
    return a, e
lines = json.loads(sys.argv[2]); top = int(sys.argv[3]) if len(sys.argv) > 3 else 5
for l in lines:
    res = []
    for v in (l, l + ' ', ' ' + l, l + '  '):
        for r in range(2, 13):
            for off in range(2 * (r - 1)):
                d = rail_decrypt(v, r, off); a, e = sc(d)
                res.append((e + 0.5 * a, e, a, r, off, d))
    res.sort(key=lambda x: -x[0]); seen = set()
    print('line', repr(l))
    n = 0
    for x in res:
        if x[5] in seen: continue
        seen.add(x[5]); n += 1
        print('   %.2f exact=%.2f ana=%.2f r=%d off=%d %r' % x)
        if n >= top: break
