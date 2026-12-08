#!/usr/bin/env python3
"""Is Enochian-Calls vocabulary over-represented in Liber Loagaeth?
Compare (a) Calls word types (len>=4) found as substrings of the Loagaeth table stream and
(b) exact type matches with leaf-1 words, against the same counts for length-matched random
vocabularies drawn from other languages' word types. Prints counts only."""
import json, re, random, sys, collections
sys.path.insert(0, sys.argv[4])
from analyze import red, red_words
D = json.load(open(sys.argv[1])); refdir = sys.argv[3]
calls = open(sys.argv[2]).read().split('The Corrected Enochian Keys, 1-19')[1].split('The Aethyrs')[0]
cw = red_words(re.sub(r'=+', ' ', calls))
stream = red(''.join(l['text'] for l in D['leaves']))
l1 = set(w for w in (red(x) for x in D['leaf1_words']) if w)
calls4 = sorted(set(w for w in cw if len(w) >= 4))
calls3 = sorted(set(w for w in cw if len(w) >= 3))
def count(types4, types3):
    return sum(1 for w in types4 if w in stream), len(set(types3) & l1)
obs = count(calls4, calls3)
print('Calls: substr hits %d/%d, exact leaf-1 matches %d/%d' % (obs[0], len(calls4), obs[1], len(calls3)))
rng = random.Random(5)
res = {'calls': {'substr': obs[0], 'n4': len(calls4), 'exact': obs[1], 'n3': len(calls3)}}
for code, nm in [('la', 'Latin'), ('it', 'Italian'), ('cy', 'Welsh'), ('eu', 'Basque'), ('tr', 'Turkish'), ('fi', 'Finnish'), ('hu', 'Hungarian'), ('de', 'German')]:
    ws = collections.Counter(red_words(open(f'{refdir}/{code}.txt').read()[:3000000]))
    bylen = collections.defaultdict(list)
    for w, c in ws.items():
        if c >= 2: bylen[len(w)].append(w)
    sub, ex = [], []
    for t in range(20):
        s4 = [rng.choice(bylen[len(w)]) for w in calls4 if bylen[len(w)]]
        s3 = [rng.choice(bylen[len(w)]) for w in calls3 if bylen[len(w)]]
        a, b = count(set(s4), set(s3)); sub.append(a); ex.append(b)
    res[nm] = {'substr_mean': sum(sub) / len(sub), 'substr_max': max(sub), 'exact_mean': sum(ex) / len(ex), 'exact_max': max(ex)}
    print('%-10s substr mean %.1f max %d | exact mean %.1f max %d' % (nm, res[nm]['substr_mean'], max(sub), res[nm]['exact_mean'], max(ex)))
json.dump(res, open(sys.argv[5], 'w'), indent=1)
