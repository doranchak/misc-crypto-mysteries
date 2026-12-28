"""H2 (usage: pairs_pattern.py <count_1w.txt> <out_dir> [max words in word 3, default 2] [variants, default abc]): glyph pairs = letters of a KEYED 6x6 square (i.e. a mono-substitution of pair tokens).
Search English word sequences that fit the token pattern of the three words.
Usage: python3.11 -I pairs_pattern.py <count_1w.txt> <out_dir>
"""
import sys, math, collections

W = ["ABBCDEAEDE", "BCDE", "ACFAADDCBCBDEDDAEDEAC"]
words = []
for line in open(sys.argv[1]):
    w, c = line.split('\t')
    if w.isalpha(): words.append((w.upper(), int(c)))
words = words[:40000]
tot = sum(c for _, c in words)
LP = {w: math.log10(c / tot) for w, c in words}
ONE = {'A', 'I', 'O'}
LP = {w: p for w, p in LP.items() if len(w) > 1 or w in ONE}
def sig(seq):
    d = {}
    return tuple(d.setdefault(x, len(d)) for x in seq)
bylen = collections.defaultdict(list)
bysig = collections.defaultdict(list)
for w, p in LP.items():
    bylen[len(w)].append((w, p)); bysig[sig(w)].append((w, p))

def toks(w, off):
    w = w[off:]
    return [w[i:i + 2] for i in range(0, len(w) - 1, 2)]

def fits(word, tk, m, inv):
    m2, inv2 = dict(m), dict(inv)
    for ch, t in zip(word, tk):
        if t in m2:
            if m2[t] != ch: return None
        else:
            if ch in inv2: return None
            m2[t] = ch; inv2[ch] = t
    return m2, inv2

def splits(tk, m, inv, maxw, acc, out, score):
    if not tk:
        out.append((score, ' '.join(acc))); return
    if maxw == 0: return
    for L in range(1, len(tk) + 1):
        for w, p in bysig.get(sig(tk[:L]), []):
            r = fits(w, tk[:L], m, inv)
            if r: splits(tk[L:], r[0], r[1], maxw - 1, acc + [w], out, score + p)

OUT = sys.argv[2]
MAXW = int(sys.argv[3]) if len(sys.argv) > 3 else 2
VARS = (('a: word3 drop last glyph', W[2][:-1]),
        ('b: word3 drop first glyph', W[2][1:]),
        ('c: word3 with a second C after glyph 16 (AC|CF...)', W[2][:2] + 'C' + W[2][2:]))
SEL = sys.argv[4] if len(sys.argv) > 4 else 'abc'
for name, w3 in VARS:
    if name[0] not in SEL: continue
    T = [toks(W[0], 0), toks(W[1], 0), toks(w3, 0)]
    results = []
    # words 1 and 2 must each be single words
    for w1, p1 in bysig.get(sig(T[0]), []):
        r = fits(w1, T[0], {}, {})
        if not r: continue
        for w2, p2 in bysig.get(sig(T[1]), []):
            r2 = fits(w2, T[1], *r)
            if not r2: continue
            out = []
            splits(T[2], r2[0], r2[1], MAXW, [], out, 0.0)
            for s, txt in out:
                results.append((p1 + p2 + s - 2.0 * txt.count(' '), w1 + ' ' + w2 + ' / ' + txt))
    results.sort(reverse=True)
    with open(OUT + '/h2_pattern_%s.txt' % name[0], 'w') as f:
        for s, t in results[:500]: f.write('%.2f\t%s\n' % (s, t))
    print(name, 'tokens:', T, '-> fits:', len(results))
