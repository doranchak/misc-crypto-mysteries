"""Step 4: self-training kNN + cross-page consensus.

Every grid was photographed twice (puzzle page img-001..018 and solution page
img-019..036).  Training labels start from row-level Tesseract reads that the
kNN agrees with, then are replaced by cells where the two independent page
photos receive the same kNN label.  Output SCRATCH/consensus.pkl:
  {puzzle: dict(R, K, A (puzzle-page labels), B (solution-page labels),
                sA, sB (kNN vote shares))}"""
import pickle
from collections import Counter, defaultdict
import numpy as np
from classify import load, norm_rows, SCRATCH

K_NN = 7


def knn(X, tr_idx, tr_lab, exclude_self=True):
    S = X @ X[tr_idx].T
    if exclude_self:
        pos = {t: i for i, t in enumerate(tr_idx)}
        for t, i in pos.items():
            S[t, i] = -9
    nn = np.argsort(-S, 1)[:, :K_NN]
    pred, share = [], []
    for i in range(len(X)):
        v = Counter()
        for j in nn[i]:
            v[tr_lab[j]] += max(S[i, j], 0)
        (a, wa), = v.most_common(1)
        pred.append(a)
        share.append(wa / (sum(v.values()) + 1e-9))
    return np.array(pred), np.array(share)


def main():
    G, keys, F = load()
    X = norm_rows(F.reshape(len(F), -1))
    rowlab, _ = pickle.load(open(SCRATCH + '/tess_rows.pkl', 'rb'))
    pred0 = pickle.load(open(SCRATCH + '/knn_pred.pkl', 'rb'))
    lab = np.array([rowlab.get(k, '?') for k in keys])
    tr = np.array([i for i, k in enumerate(keys) if lab[i] != '?' and lab[i] == pred0[k]])
    trl = lab[tr]
    idx = {k: i for i, k in enumerate(keys)}
    # pair each puzzle-page cell with its solution-page twin
    pairs = []
    dims = {}
    for (k, pz, r, c) in keys:
        if k <= 18:
            ks = k + 18
            pairs.append((idx[(k, pz, r, c)], idx[(ks, pz, r, c)]))
    for g in G:
        dims[g['puzzle']] = (g['R'], g['K'])
    pairs = np.array(pairs)
    for it in range(4):
        pred, share = knn(X, tr, trl)
        agree = pred[pairs[:, 0]] == pred[pairs[:, 1]]
        print('iter', it, 'train', len(tr), 'pair agreement %.4f' % agree.mean(), 'disagree', int((~agree).sum()))
        good = pairs[agree & (share[pairs[:, 0]] > 0.6) & (share[pairs[:, 1]] > 0.6)]
        tr = np.concatenate([good[:, 0], good[:, 1]])
        trl = pred[tr]
    out = {}
    for pz, (R, K) in dims.items():
        A = [['?'] * K for _ in range(R)]; B = [['?'] * K for _ in range(R)]
        sA = np.zeros((R, K)); sB = np.zeros((R, K))
        out[pz] = dict(R=R, K=K, A=A, B=B, sA=sA, sB=sB)
    for (k, pz, r, c), i in idx.items():
        d = out[pz]
        if k <= 18:
            d['A'][r][c] = pred[i]; d['sA'][r, c] = share[i]
        else:
            d['B'][r][c] = pred[i]; d['sB'][r, c] = share[i]
    pickle.dump(out, open(SCRATCH + '/consensus.pkl', 'wb'))


if __name__ == '__main__':
    main()
