"""Non-uniqueness demo (cf. Rehling 2014 part 3): a plain word-bigram model, trained on public-domain Gutenberg
books, finds many fluent-ish word sequences for every line of the code.  If a crude model can do this, a human
can do it better -- so a sentence that fits the initials is no evidence that it is *the* sentence.
Usage: python backronyms.py <shard.parquet>  (venv python) -> ../results/backronyms.json"""
import sys, os, json, re, math, collections, heapq
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import VARIANTS

H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', 'results')
pf = pq.ParquetFile(sys.argv[1]); tb = pf.read_row_group(0, columns=['text'])
TOK = re.compile(r"[a-z\u00c0-\u024f]+(?:'[a-z]+)?|[.!?;]")
OKW = re.compile(r"[a-z]+(?:'[a-z]+)?$")
STOP1 = {'mr', 'mrs', 'st', 'th', 'dr', 'ii', 'iii', 'iv', 'vi', 'ch', 'co'}
uni, bi = collections.Counter(), collections.Counter()
for t in tb.column('text').to_pylist()[:220]:
    if not t: continue
    toks = TOK.findall(t[2000:-20000].lower())
    prev = '<s>'
    for w in toks:
        if w in '.!?;': prev = '<s>'; continue
        uni[w] += 1; bi[(prev, w)] += 1; prev = w
V = sum(uni.values())
by_letter = collections.defaultdict(list)
for w, c in uni.most_common(20000):
    if c >= 5 and OKW.match(w) and w not in STOP1 and (len(w) > 1 or w in ('a', 'i', 'o')): by_letter[w[0]].append(w)
prevc = collections.Counter()
for (a, b), c in bi.items(): prevc[a] += c
def lp(a, b):
    pu = (uni[b] + 0.1) / (V + 2000)
    pb = bi[(a, b)] / prevc[a] if prevc[a] else 0
    return math.log(0.85 * pb + 0.15 * pu)
def search(pat, beam=300, k=6):
    states = [(0.0, ['<s>'])]
    for ch in pat.lower():
        nxt = []
        for s, seq in states:
            for w in by_letter[ch][:1500]:
                nxt.append((s + lp(seq[-1], w), seq + [w]))
        states = heapq.nlargest(beam, nxt, key=lambda x: x[0])
    out, seen = [], set()
    for s, seq in sorted(states, key=lambda x: -x[0]):
        key = ' '.join(seq[1:4])
        if key in seen: continue
        seen.add(key); out.append(' '.join(seq[1:]))
        if len(out) >= k: break
    return out
res = {}
for pat in VARIANTS['police'] + ['WRGOABABD', 'WTBIMPANETP', 'MLIAOI']:
    res[pat] = search(pat)
    print(pat, len(res[pat]))
json.dump(res, open(os.path.join(R, 'backronyms.json'), 'w'), indent=1)
