"""Evidence check: how many of the 24 G-delimited glyph words read as a real English word (CMUdict pronunciation,
stress stripped, top-60k Norvig words) under the final key, versus under random permutations of the same key
(sound sets shuffled among the 28 non-divider glyphs).  Usage: python3.11 -I validate.py CMUDICT COUNT_1W [N]"""
import sys, os, re, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
key = {k: set(v['arpa']) for k, v in json.load(open(os.path.join(HERE, 'key.json'))).items() if not k.startswith('_')}
top = {}
for i, line in enumerate(open(sys.argv[2])):
    if i >= 60000: break
    top[line.split()[0]] = i
prons = {}
for line in open(sys.argv[1], encoding='latin-1'):
    p = line.split('#')[0].split()
    if not p: continue
    w = re.sub(r'\(\d+\)$', '', p[0])
    if w not in top: continue
    ph = tuple(re.sub(r'\d', '', x) for x in p[1:])
    prons.setdefault(len(ph), []).append((ph, w))
words = []
for nm, t in load():
    cur = []
    for g in t + ['G']:
        if g == 'G':
            if cur: words.append(tuple(cur))
            cur = []
        else: cur.append(g)
def readings(w, k):
    out = []
    for ph, word in prons.get(len(w), []):
        if all(ph[i] in k[g] for i, g in enumerate(w)): out.append(word)
    return out
def count(k):
    return sum(1 for w in words if readings(w, k))
real = count(key)
res = {'n_words': len(words), 'real_key_words_read': real,
       'per_word': [[' '.join(w), sorted(set(readings(w, key)), key=lambda x: top[x])[:6]] for w in words]}
N = int(sys.argv[3]) if len(sys.argv) > 3 else 2000
glyphs = [g for g in key if g != 'G' and key[g]]
vals = [key[g] for g in glyphs]
rng = random.Random(1); null = []
for _ in range(N):
    v = vals[:]; rng.shuffle(v)
    k = dict(key); k.update(dict(zip(glyphs, v)))
    null.append(count(k))
res['null_counts'] = {str(c): null.count(c) for c in sorted(set(null))}
res['null_mean'] = sum(null) / N; res['null_max'] = max(null)
json.dump(res, open(os.path.join(ROOT, 'results', 'validate.json'), 'w'), indent=1)
print('real', real, 'of', len(words), '| null mean %.2f max %d over %d permuted keys' % (res['null_mean'], res['null_max'], N))
