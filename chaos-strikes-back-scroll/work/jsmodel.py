"""Build the small models the in-page workbench uses: a quantised character trigram LM with
word breaks (27^3 bytes, base64) and a 10k-word dictionary. Also reference scores."""
import sys, json, base64, random, math; sys.path.insert(0, '.')
from common import *
import numpy as np
def build():
    t = load_corpus(); V = 27
    s = np.array([0 if c == ' ' else ord(c) - 64 for c in t])
    def counts(k):
        ids = np.zeros(len(s) - k + 1, dtype=np.int64)
        for j in range(k): ids = ids * V + s[j:len(s) - k + 1 + j]
        return np.bincount(ids, minlength=V ** k).astype(float).reshape((V,) * k)
    c1, c2, c3 = counts(1), counts(2), counts(3)
    p1 = (c1 + .5) / (c1.sum() + .5 * V)
    def cond(c):
        d = c.sum(axis=-1, keepdims=True); return np.where(d > 0, c / np.maximum(d, 1), 1 / V)
    P = .6 * cond(c3) + .3 * cond(c2)[None] + .1 * p1[None, None]
    q = np.clip(np.round(-np.log(P) * 20), 0, 255).astype(np.uint8).ravel()
    return q
def score(q, words):
    a = [0, 0] + sum([[ord(c) - 64 for c in w] + [0] for w in words], [])
    lp = [-int(q[(a[i] * 27 + a[i + 1]) * 27 + a[i + 2]]) / 20 for i in range(len(a) - 2)]
    return sum(lp) / len(lp)
if __name__ == '__main__':
    q = build(); rnd = random.Random(1)
    corpus = load_corpus(); gib = Gibberish(seed=3)
    eng = english_samples(corpus, 300, seed=77)
    def vig(w):
        k = [rnd.randrange(26) for _ in range(rnd.randint(3, 8))]; out = []; i = 0
        for x in w:
            out.append(''.join(A[(A.index(c) + k[(i + j) % len(k)]) % 26] for j, c in enumerate(x))); i += len(x)
        return out
    ref = dict(scroll=score(q, CT_WORDS),
               english=float(np.mean([score(q, w) for w in eng])),
               gibberish=float(np.mean([score(q, gib.text()) for _ in range(300)])),
               cipher=float(np.mean([score(q, vig(w)) for w in eng])))
    web2 = {l.strip().upper() for l in open('/usr/share/dict/web2')}
    dic = [w for w, c in load_words(14000) if (len(w) > 3 or w in web2) and (len(w) > 1 or w in 'AIO')][:10000]
    json.dump(dict(lm=base64.b64encode(q.tobytes()).decode(), ref=ref, dict=dic), open('jsmodel.json', 'w'))
    print(ref, len(dic))
