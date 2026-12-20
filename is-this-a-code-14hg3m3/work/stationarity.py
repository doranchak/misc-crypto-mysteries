# Halves chi-square (first vs second half symbol counts) and late-onset test: real vs English passages
import sys, os, random, collections, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from variants import variant
def chi_halves(t):
    h = len(t) // 2; A = collections.Counter(t[:h]); B = collections.Counter(t[h:]); x = 0
    for g in set(t):
        e = (A[g] + B[g]) / 2; x += (A[g] - e) ** 2 / e + (B[g] - e) ** 2 / e
    return x
def late_onset(t, mincount=10):
    # largest first-occurrence index (as fraction) among symbols with >= mincount occurrences
    first = {}; c = collections.Counter(t)
    for i, g in enumerate(t): first.setdefault(g, i)
    return max(first[g] / len(t) for g in c if c[g] >= mincount)
seq = variant(pairs=['kk', 'bb', 'ss', 'e'], canon=True)
print('real: halves chi2 %.1f, types %d, late onset (symbol with >=10 uses first seen at fraction) %.3f' % (chi_halves(seq), len(set(seq)), late_onset(seq)))
texts = []
for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "corpus*", "pg*.txt")):
    src = open(f).read(); texts.append(''.join(c for c in src.lower() if 'a' <= c <= 'z'))
chis = []; lates = []
for k in range(2000):
    rng = random.Random(k); s = texts[k % len(texts)]; st = rng.randrange(0, len(s) - 723); p = s[st:st + 723]
    chis.append(chi_halves(p)); lates.append(late_onset(p))
rc, rl = chi_halves(seq), late_onset(seq)
print('english passages >= real chi2: %d of %d; >= real late onset: %d of %d' % (sum(c >= rc for c in chis), len(chis), sum(l >= rl for l in lates), len(lates)))
chis.sort(); lates.sort()
print('english 723-letter passages (n=2000): halves chi2 median %.1f, 99th pct %.1f, max %.1f' % (chis[1000], chis[1980], chis[-1]))
print('english late onset: median %.3f, 99th pct %.3f, max %.3f' % (lates[1000], lates[1980], lates[-1]))
