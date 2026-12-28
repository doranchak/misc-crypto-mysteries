# Pattern-word search for the symbol pattern  abcd-ceffg / bgahaf.ij  (mono-substitution;
# "-" and "." taken as punctuation, line break = word break).  Word list: Norvig count_1w.txt (argv[1]).
import sys, math
N = int(sys.argv[2]) if len(sys.argv) > 2 else 100000
words = []
for i, line in enumerate(open(sys.argv[1])):
    if i >= N: break
    w, c = line.split('\t'); w = w.upper()
    if w.isalpha(): words.append((w, int(c)))
freq = dict(words)
def pat(w):
    m = {}; return tuple(m.setdefault(ch, len(m)) for ch in w)
W1 = [w for w, c in words if len(w) == 4 and pat(w) == (0, 1, 2, 3)]
W2 = [w for w, c in words if len(w) == 5 and pat(w) == (0, 1, 2, 2, 3)]
W3 = {}
for w, c in words:
    if len(w) == 6 and w[2] == w[4] and len(set(w)) == 5:
        W3.setdefault((w[0], w[1], w[2], w[5]), []).append(w)
W1by = {}
for w in W1: W1by.setdefault(w[2], []).append(w)
res = []
for w2 in W2:
    for w1 in W1by.get(w2[0], []):
        if set(w1) & set(w2) != {w2[0]}: continue
        used = set(w1) | set(w2)
        for w3 in W3.get((w1[1], w2[4], w1[0], w2[2]), []):
            if w3[3] in used: continue
            s = sum(math.log10(freq[x]) for x in (w1, w2, w3))
            res.append((s, w1, w2, w3))
res.sort(reverse=True)
print(len(res), 'triples (w1-w2 w3)')
for r in res[:30]: print('%.1f %s-%s %s' % r)
# also pairs w1-w2 alone (top), and w3 alone ignoring w1/w2
pairs = sorted(((math.log10(freq[w1]) + math.log10(freq[w2]), w1, w2) for w2 in W2 for w1 in W1by.get(w2[0], []) if set(w1) & set(w2) == {w2[0]}), reverse=True)
print(len(pairs), 'pairs; top:', ' '.join('%s-%s' % (a, b) for s, a, b in pairs[:40]))
