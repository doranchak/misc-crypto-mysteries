"""Step 6: which language's 5-gram statistics does the scroll's letter sequence resemble?
For each AZdecrypt language model: score of the scroll (words run together, and per word with
boundaries ignored) vs. 2000 shuffles of its own letters -> z-score of local structure.
For scale, the same is computed for an English-like gibberish text and a real English text."""
import sys, gzip, glob, json, random
sys.path.insert(0, '.')
from common import *
import numpy as np
NGD = os.path.expanduser('~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/')
models = {'english (reddit)': NGD + '5-grams_english_jarlve_reddit_v1912.gz'}
for f in sorted(glob.glob(NGD + 'Languages/5-grams_*_jarlve_wortschatz_v1.gz')):
    models[os.path.basename(f).split('_')[1]] = f
W = np.array([26 ** 4, 26 ** 3, 26 ** 2, 26, 1])
def sc(T, idx):
    g = idx[..., :-4] * W[0] + idx[..., 1:-3] * W[1] + idx[..., 2:-2] * W[2] + idx[..., 3:-1] * W[3] + idx[..., 4:]
    return T[g].mean(axis=-1)
rnd = np.random.default_rng(1)
gib = Gibberish(seed=5)
corpus = load_corpus()
samples = {'scroll': CT,
           'gibberish (English-like)': ''.join(gib.text()),
           'real English': re.sub(' ', '', ' '.join(english_samples(corpus, 1, seed=12)[0]))[:56]}
out = {}
for name, f in models.items():
    raw = gzip.open(f).read()
    if len(raw) != 26 ** 5: print('skip', name, len(raw)); continue
    T = np.frombuffer(raw, dtype=np.uint8).astype(np.float32)
    row = {}
    for sname, s in samples.items():
        c = np.array([A.index(x) for x in s])
        sh = np.array([rnd.permutation(c) for _ in range(2000)])
        v = float(sc(T, c[None])[0]); n = sc(T, sh)
        row[sname] = dict(score=v, z=float((v - n.mean()) / n.std()))
    out[name] = row
    print(f"{name:18s} " + '  '.join(f"{k}: {v['score']:.1f} (z {v['z']:+.1f})" for k, v in row.items()))
json.dump(out, open('out_langprofile.json', 'w'), indent=1)
