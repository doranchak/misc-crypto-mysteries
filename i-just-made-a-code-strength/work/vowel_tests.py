# Sukhotin vowel identification + dot/stroke adjacency, compared with English baseline from count_1w.
import sys, os, collections, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import streams
def sukhotin(words):
    syms = sorted({s for w in words for s in w}); M = collections.Counter()
    for w in words:
        for a, b in zip(w, w[1:]):
            if a != b: M[a, b] += 1; M[b, a] += 1
    rs = {s: sum(M[s, t] for t in syms) for s in syms}; V = []
    while True:
        cand = [s for s in syms if s not in V and rs[s] > 0]
        if not cand: break
        v = max(cand, key=lambda s: rs[s])
        if rs[v] <= 0: break
        V.append(v)
        for s in syms:
            if s not in V: rs[s] -= 2 * M[s, v]
    return V
L = streams.load(sys.argv[1]); out = {}
W = streams.items_to_words(L, 'H1')
isdot = lambda s: s.startswith('.')
adj = collections.Counter()
for w in W:
    for a, b in zip(w, w[1:]): adj[('V' if isdot(a) else 'C') + ('V' if isdot(b) else 'C')] += 1
tot = sum(adj.values())
out['H1_adjacency_dot_as_V'] = {k: round(v / tot, 3) for k, v in adj.items()}
out['H1_sukhotin_vowels'] = sukhotin(W)
out['H1_words_without_dot'] = sum(1 for w in W if len(w) >= 3 and not any(map(isdot, w)))
out['H1_words_len>=3'] = sum(1 for w in W if len(w) >= 3)
# English baseline on running-text-ish sample: weight words by count
eng = collections.Counter(); novow = 0; n3 = 0; tot_w = 0
for i, ln in enumerate(open(os.path.join(os.path.dirname(__file__), 'count_1w.txt'))):
    if i >= 20000: break
    w, c = ln.split('\t'); c = int(c)
    if not w.isalpha(): continue
    for a, b in zip(w, w[1:]): eng[('V' if a in 'aeiou' else 'C') + ('V' if b in 'aeiou' else 'C')] += c
    if len(w) >= 3:
        n3 += c
        if not any(ch in 'aeiouy' for ch in w): novow += c
t = sum(eng.values())
out['English_adjacency'] = {k: round(v / t, 3) for k, v in eng.items()}
out['English_frac_len>=3_words_without_vowel'] = round(novow / n3, 4)
json.dump(out, open(sys.argv[2], 'w'), indent=1); print(json.dumps(out, indent=1))
