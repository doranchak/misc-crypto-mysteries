import sys, random, re
from lmsolve import load_corpus, parse
from fastlm import SLM, anneal, decode
tx, corp = sys.argv[1], sys.argv[2]; R = int(sys.argv[3]); I = int(sys.argv[4])
pins = dict(p.split('=') for p in sys.argv[5].split(',')) if len(sys.argv) > 5 and sys.argv[5] else None
text, alpha = load_corpus(corp); lm = SLM(text[:2_500_000], alpha)
words = [[g[0] for g in w] for w in parse(tx)]
res = sorted((anneal(lm, words, I, random.Random(r), pins=pins) for r in range(R)), key=lambda x: -x[0])
for b, k in res[:3]:
    print(round(b / sum(map(len, words)), 3), ''.join(f'{c}={v} ' for c, v in sorted(k.items())))
b, k = res[0]
for line in open(tx):
    if not re.match(r'^[TL]\d', line): continue
    nm, body = line.split(':', 1); out = []
    for w in body.split():
        if w in '|,-': out.append(w); continue
        g = [x[0] for x in re.findall(r"[A-Za-z(]['_-]*", w)]
        out.append(''.join(k[x] for x in g))
    print(f'{nm:4} {" ".join(out):45} || {body.strip()}')
