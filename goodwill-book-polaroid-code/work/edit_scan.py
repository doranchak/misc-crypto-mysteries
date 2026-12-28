"""Robustness check for the pair reading: word 3 has 21 glyphs (odd), so try EVERY single-glyph
edit that makes it even (delete any one glyph, or insert any of the 6 glyphs at any position) and
list all single-word English fits for word 3 that are consistent with words 1-2 (?HERE HE).
Usage: python3.11 -I edit_scan.py <count_1w.txt>"""
import sys, collections
W1, W2, W3 = "ABBCDEAEDE", "BCDE", "ACFAADDCBCBDEDDAEDEAC"
words = [l.split('\t')[0].upper() for l in open(sys.argv[1])][:50000]
words = [w for w in words if w.isalpha()]
def sig(seq):
    d = {}; return tuple(d.setdefault(x, len(d)) for x in seq)
bysig = collections.defaultdict(list)
for w in words: bysig[sig(w)].append(w)
def toks(w): return [w[i:i + 2] for i in range(0, len(w) - 1, 2)]
def fits(word, tk, m, inv):
    m, inv = dict(m), dict(inv)
    for ch, t in zip(word, tk):
        if t in m:
            if m[t] != ch: return None
        else:
            if ch in inv: return None
            m[t] = ch; inv[ch] = t
    return m, inv
base = []
for w1 in bysig[sig(toks(W1))]:
    r = fits(w1, toks(W1), {}, {})
    if r:
        for w2 in bysig[sig(toks(W2))]:
            r2 = fits(w2, toks(W2), *r)
            if r2: base.append((w1, w2, r2))
edits = [('del %d' % (i + 1), W3[:i] + W3[i + 1:]) for i in range(len(W3))]
edits += [('ins %s before %d' % (g, i + 1), W3[:i] + g + W3[i:]) for i in range(len(W3) + 1) for g in 'ABCDEF']
seen = collections.defaultdict(list)
for name, w3 in edits:
    T = toks(w3)
    for w in bysig.get(sig(T), []):
        for w1, w2, (m, inv) in base:
            if fits(w, T, m, inv): seen[(w1, w2, w)].append(name)
print('words 1-2 candidates:', len(base), '| edits tried:', len(edits), '| distinct fits:', len(seen))
# evidence = equalities the fit had to satisfy: repeated tokens inside word 3 + tokens shared with words 1-2
TOK12 = set(toks(W1) + toks(W2))
def evidence(name):
    for n, w3 in edits:
        if n == name:
            T = toks(w3); return (len(T) - len(set(T))) + len(set(T) & TOK12)
rows = []
for k, v in seen.items():
    ev = max(evidence(n) for n in v)
    rows.append((ev, k, v))
rows.sort(key=lambda r: (-r[0], words.index(r[1][2])))
print('evidence = repeated pair tokens inside word 3 + pair tokens shared with words 1-2')
for ev, k, v in rows:
    print('%2d  %-30s <- %s' % (ev, ' '.join(k), '; '.join(v[:4]) + (' ...(+%d)' % (len(v) - 4) if len(v) > 4 else '')))
