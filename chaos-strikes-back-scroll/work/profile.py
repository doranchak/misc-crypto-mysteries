"""Step 1: where does the scroll sit among English, English-like gibberish and enciphered English?"""
import sys, json, random, collections, math
sys.path.insert(0, '.')
from common import *
import numpy as np

lm = CharLM(); corpus = load_corpus(); gib = Gibberish(seed=7); ws = wordset()
rnd = random.Random(11)
EN_FREQ = collections.Counter(c for c in corpus if c != ' ')
tot = sum(EN_FREQ.values()); EN_P = {c: EN_FREQ[c] / tot for c in A}
VOW = set('AEIOU')

def metrics(words):
    t = ''.join(words); s = ' '.join(words)
    runs = [len(r) for r in re.split('[AEIOUY]+', t) if r] if False else \
           [len(r) for w in words for r in re.split('[AEIOUY]+', w) if r]
    ll = sum(math.log(EN_P[c]) for c in t) / len(t)
    qu = sum(1 for w in words for i, c in enumerate(w) if c == 'Q' and i + 1 < len(w) and w[i+1] == 'U')
    q = t.count('Q')
    return dict(lm=lm.per_char(s), vowel=sum(c in VOW for c in t) / len(t),
                maxrun=max(runs) if runs else 0, cover=dict_cover(words, ws), uni=ll,
                q_not_u=q - qu)

def resplit(t, lens):
    out, i = [], 0
    for L in lens: out.append(t[i:i + L]); i += L
    return out

def mono(words, key):  return [''.join(key[c] for c in w) for w in words]
def rand_key():
    p = list(A); rnd.shuffle(p); return dict(zip(A, p))
def vc_key():
    v = list('AEIOU'); c = [x for x in A if x not in 'AEIOU']
    v2 = v[:]; c2 = c[:]; rnd.shuffle(v2); rnd.shuffle(c2)
    return {**dict(zip(v, v2)), **dict(zip(c, c2))}
def vig(words, period):
    k = [rnd.randrange(26) for _ in range(period)]; out = []; i = 0
    for w in words:
        s = ''
        for c in w: s += A[(A.index(c) + k[i % period]) % 26]; i += 1
        out.append(s)
    return out

N = 1500
eng = english_samples(corpus, N, seed=3)
classes = collections.OrderedDict()
classes['English prose'] = eng
classes['English-like gibberish (Markov)'] = [gib.text() for _ in range(N)]
classes['Simple substitution of English'] = [mono(w, rand_key()) for w in eng]
classes['Vowel/consonant-preserving substitution'] = [mono(w, vc_key()) for w in eng]
classes['Vigenere (period 3-8) of English'] = [vig(w, rnd.randint(3, 8)) for w in eng]
def anag(w):
    t = list(''.join(w)); rnd.shuffle(t); return resplit(''.join(t), [len(x) for x in w])
classes['Anagram/transposition of English'] = [anag(w) for w in eng]

scroll = metrics(CT_WORDS)
print('SCROLL', {k: round(v, 3) for k, v in scroll.items()})
summary = {'scroll': scroll, 'classes': {}}
for name, samples in classes.items():
    M = [metrics(w) for w in samples]
    row = {}
    for k in scroll:
        arr = np.array([m[k] for m in M])
        row[k] = dict(mean=float(arr.mean()), sd=float(arr.std()),
                      frac_le=float((arr <= scroll[k]).mean()),
                      p05=float(np.percentile(arr, 5)), p95=float(np.percentile(arr, 95)))
    summary['classes'][name] = row
    print(f"{name:42s} " + '  '.join(f"{k}={row[k]['mean']:.3f}±{row[k]['sd']:.3f} (≤scroll {row[k]['frac_le']:.3f})" for k in scroll))
json.dump(summary, open('out_profile.json', 'w'), indent=1)
