# Summary statistics for the report.
import sys, os, json, collections, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import streams
L = streams.load(sys.argv[1]); out = {}
for m in ('H1', 'H1b', 'H2', 'H3'):
    W = streams.items_to_words(L, m); c = collections.Counter(s for w in W for s in w); N = sum(c.values())
    ic = sum(v*(v-1) for v in c.values())/(N*(N-1))
    out[m] = {'words': len(W), 'symbols': N, 'types': len(c), 'IC': round(ic, 4), 'IC_x26': round(ic*26, 2),
              'one_symbol_words': sum(len(w) == 1 for w in W),
              'distinct_one_symbol_words': len({tuple(w) for w in W if len(w) == 1}),
              'lengths': collections.Counter(len(w) for w in W).most_common()}
W = streams.items_to_words(L, 'H1')
wc = collections.Counter(' '.join(w) for w in W)
out['repeated_words_H1'] = {k: v for k, v in wc.items() if v > 1}
out['periods'] = sum(t.startswith('.p@') for line in L for t in line)
isv = lambda s: s.startswith('.') or s == 'D'
out['H1_len3_words_without_dot_or_D'] = [' '.join(w) for w in W if len(w) >= 3 and not any(map(isv, w))]
out['H1_len3_words_without_dot'] = [' '.join(w) for w in W if len(w) >= 3 and not any(s.startswith('.') for s in w)]
# English expectations from count_1w top 20k: share of 1-letter tokens, IC
cnt = {}
for i, ln in enumerate(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'count_1w.txt'))):
    if i >= 20000: break
    w, n = ln.split('\t')
    if w.isalpha(): cnt[w] = int(n)
for k in list(cnt):
    if len(k) == 1 and k not in 'ai': del cnt[k]
tot = sum(cnt.values()); out['English_one_letter_word_share'] = round(sum(v for k, v in cnt.items() if len(k) == 1)/tot, 4)
lc = collections.Counter()
for k, v in cnt.items():
    for ch in k: lc[ch] += v
T = sum(lc.values()); out['English_IC'] = round(sum((v/T)**2 for v in lc.values()), 4)
json.dump(out, open(sys.argv[2], 'w'), indent=1); print(json.dumps(out, indent=1))
