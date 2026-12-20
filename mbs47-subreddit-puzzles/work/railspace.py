"""railspace.py: rail-fence decrypt one line under a fixed substitution, trying spacing variants
(each run of spaces may be 0..2 spaces longer/shorter, plus leading/trailing spaces) and all offsets.
Prints the best candidates by exact-dictionary-word share + quadgram score.
usage: railspace.py LINE SUBST(cK|aK) [maxrails]"""
import sys, os, itertools, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from railscan2 import ana_score

def spacing_variants(line, maxv=4000):
    parts = re.split(r'( +)', line.strip())
    words = parts[0::2]; gaps = [len(g) for g in parts[1::2]]
    opts = [sorted(set([max(1, g - 1), g, g + 1])) for g in gaps]
    out = []
    for combo in itertools.product(*opts):
        s = words[0]
        for g, w in zip(combo, words[1:]): s += ' ' * g + w
        for pre in ('', ' '):
            for suf in ('', ' ', '  '):
                out.append(pre + s + suf)
        if len(out) > maxv: break
    return out

def run(line, sub, maxr=12, top=10):
    k = int(sub[1:])
    res = []
    for v in spacing_variants(line):
        v2 = caesar(v, k) if sub[0] == 'c' else caesar(atbash(v), k)
        for r in range(2, maxr + 1):
            for off in range(2 * (r - 1)):
                d = rail_decrypt(v2, r, off)
                a, e = ana_score(d)
                res.append((e + a * 0.5 + (qscore(d) + 12) / 4, e, a, r, off, d))
    res.sort(key=lambda x: -x[0])
    seen = set(); out = []
    for x in res:
        if x[5] in seen: continue
        seen.add(x[5]); out.append(x)
        if len(out) >= top: break
    return out

if __name__ == '__main__':
    for t, e, a, r, off, d in run(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 12):
        print('%.2f exact=%.2f ana=%.2f r=%d off=%d %r' % (t, e, a, r, off, d))
