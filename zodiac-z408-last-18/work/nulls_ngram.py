"""T1: does EBEORIETEMETHHPITI read like English, or like filler? Score it against null sets."""
import sys, os, random, re, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z408lib import *
import lm
random.seed(408)
sets = {}
sets['Z408 body plaintext windows (as enciphered)'] = [BODY_P[i:i+18] for i in range(0, 390-17)]
u = ''.join(open(os.path.join(D, 'z340-untransposed-pt.txt')).read().split()) if os.path.exists(os.path.join(D, 'z340-untransposed-pt.txt')) else ''
sets['Z340 plaintext windows'] = [u[i:i+18] for i in range(0, len(u)-17)]
letters = re.sub('[^A-Z]', '', open(os.path.join(HERE, '..', '..', 'zodiac-z32-cipher', 'data', 'zodiac-letters-combined.txt')).read().upper())
letters = letters.replace(BODY_P[:200], '')  # crude: drop the embedded Z408 solution if present
idx = random.sample(range(len(letters) - 18), 600)
sets['Zodiac letters, random 18-letter windows'] = [letters[i:i+18] for i in idx]
syms = SYMS
sets['Filler: 18 symbols drawn uniformly from the 54-symbol key'] = [''.join(KEY[random.choice(syms)] for _ in range(18)) for _ in range(1000)]
fr = collections.Counter(BODY_C); fs = list(fr); fw = [fr[s] for s in fs]
sets['Filler: symbols drawn with Z408 body frequencies'] = [''.join(KEY[s] for s in random.choices(fs, fw, k=18)) for _ in range(1000)]
def frag():
    out = ''
    while len(out) < 18:
        L = random.choice([1, 2, 2, 3, 3, 4]); j = random.randrange(0, 390 - L)
        out += BODY_P[j:j+L]
    return out[:18]
sets['Filler: copied fragments (1-4 symbols) of the body'] = [frag() for _ in range(1000)]
sets['Shuffled EBEORIETEMETHHPITI'] = [''.join(random.sample(LASTP, 18)) for _ in range(1000)]
tgt = lm.score([LASTP])[0]
res = {'target': {'text': LASTP, 'total': tgt[0], 'ng': tgt[1], 'ws': tgt[2], 'seg': tgt[3]}, 'sets': {}}
print('target', tgt)
for name, xs in sets.items():
    sc = lm.score(xs)
    tot = sorted(s[0] for s in sc)
    le = sum(t <= tgt[0] for t in tot) / len(tot)
    q = lambda p: tot[min(len(tot)-1, int(p*len(tot)))]
    res['sets'][name] = {'n': len(tot), 'frac_le_target': le, 'p05': q(.05), 'median': q(.5), 'p95': q(.95), 'hist': tot}
    print(f'{name:60s} n={len(tot):4d} median={q(.5):7.1f} p05={q(.05):7.1f} p95={q(.95):7.1f}  frac<=target={le:.3f}')
json.dump(res, open(os.path.join(HERE, 'results', 'ngram_nulls.json'), 'w'))
