import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(os.path.join(HERE, '..', 'results', 'transcription.json')))
CT = {k: ''.join(v) for k, v in C.items()}
ROWS = C
EN = dict(zip('abcdefghijklmnopqrstuvwxyz',[8.167,1.492,2.782,4.253,12.702,2.228,2.015,6.094,6.966,0.153,0.772,4.025,2.406,6.749,7.507,1.929,0.095,5.987,6.327,9.056,2.758,0.978,2.360,0.150,1.974,0.074]))
import numpy as np, gzip
_NG = {}
def ngram_table(n=5):
    if n in _NG: return _NG[n]
    base = os.path.expanduser('~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/')
    fn = {5: '5-grams_english_jarlve_reddit_v1912.gz', 4: '4-grams_english_beijinghouse_10TB_v7.gz'}[n]
    cache = f'/private/tmp/claude-501/s/002892596617/scratchpad/ng{n}_55.npy'
    if os.path.exists(cache):
        t = np.load(cache)
    else:
        t = np.frombuffer(gzip.open(base + fn).read(), dtype=np.uint8).astype(np.float32)
        np.save(cache, t)
    _NG[n] = t
    return t
def score(s, n=5):
    """mean n-gram byte score per n-gram for lowercase string s"""
    t = ngram_table(n)
    a = np.frombuffer(s.encode(), dtype=np.uint8).astype(np.int64) - 97
    if len(a) < n: return 0
    idx = np.zeros(len(a) - n + 1, dtype=np.int64)
    for k in range(n): idx = idx * 26 + a[k:len(a) - n + 1 + k]
    return float(t[idx].mean())
def caesar(s, sh):
    return ''.join(chr((ord(c) - 97 - sh) % 26 + 97) for c in s)
