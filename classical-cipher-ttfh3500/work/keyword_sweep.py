"""Dictionary sweep of keyword-mixed alphabets for Quagmire III (the usual Kryptos-style attack),
run twice: with naive period-3 key classes (i mod 3, what the first attempt assumed) and with
the classes from the blind slip detector (postmortem.py). For each keyword alphabet K the best
shift per class is chosen by monogram fit, then the whole decryption is quadgram-scored.
Prints only ranks and scores. Run: /opt/homebrew/bin/python3.11 keyword_sweep.py [wordlist]"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from qg import Q, A
import solve
ct = open(os.path.join(HERE, 'ct.txt')).read().strip()
L = ct.replace('?', ''); n = len(L); t = np.array([A.index(c) for c in L])
E = np.array([8.167,1.492,2.782,4.253,12.702,2.228,2.015,6.094,6.966,0.153,0.772,4.025,2.406,6.749,7.507,1.929,0.095,5.987,6.327,9.056,2.758,0.978,2.360,0.150,1.974,0.074]); lE = np.log(E/E.sum())
pm = json.load(open(os.path.join(HERE, '..', 'results', 'postmortem.json')))
CLS = {'naive_i_mod_3': np.arange(n) % 3,
       'blind_slip_classes': np.array([(i + p) % 3 for i, p in enumerate(pm['blind_phase_per_letter'])])}
wl = sys.argv[1] if len(sys.argv) > 1 else '/usr/share/dict/words'
alphas = {}
for w in open(wl, encoding='utf-8', errors='ignore'):
    w = w.strip().upper()
    if not w.isalpha() or not w.isascii() or len(w) < 3: continue
    k = ''.join(dict.fromkeys(w + A))
    alphas.setdefault(k, w)
keys = list(alphas)
P = np.array([[A.index(c) for c in k] for k in keys])           # m x 26
INV = np.argsort(P, axis=1)
out = {'wordlist': wl, 'distinct_alphabets': len(keys)}
for name, cls in CLS.items():
    Y = INV[:, t]                                                # m x n positions in K
    best_s = np.zeros((len(keys), 3), int)
    for c in range(3):
        Yc = Y[:, cls == c]
        sc = np.stack([lE[np.take_along_axis(P, (Yc - s) % 26, 1)].sum(1) for s in range(26)], 1)
        best_s[:, c] = sc.argmax(1)
    scores = np.empty(len(keys))
    for lo in range(0, len(keys), 4000):
        Yb = Y[lo:lo+4000]; Pb = P[lo:lo+4000]; Sb = best_s[lo:lo+4000]
        pt = np.take_along_axis(Pb, (Yb - Sb[:, cls]) % 26, 1)
        idx = ((pt[:, :-3]*26+pt[:, 1:-2])*26+pt[:, 2:-1])*26+pt[:, 3:]
        scores[lo:lo+4000] = Q[idx].sum(1) / (n - 3)
    order = np.argsort(-scores)
    gk = ''.join(dict.fromkeys('GIRASOL' + A)); gi = keys.index(gk) if gk in keys else None
    out[name] = {'top5': [(alphas[keys[i]], round(float(scores[i]), 3), ''.join(A[P[i][s]] for s in best_s[i])) for i in order[:5]],
                 'girasol_rank': (int(np.where(order == gi)[0][0]) + 1) if gi is not None else None,
                 'girasol_score': round(float(scores[gi]), 3) if gi is not None else None,
                 'girasol_key_letters': ''.join(A[P[gi][s]] for s in best_s[gi]) if gi is not None else None}
    print(name, out[name], flush=True)
json.dump(out, open(os.path.join(HERE, '..', 'results', 'keyword_sweep.json'), 'w'), indent=1)
