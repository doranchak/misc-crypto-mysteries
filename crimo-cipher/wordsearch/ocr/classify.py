"""Step 3: template classifier.  Prototypes are bootstrapped from row-level
Tesseract labels (rows whose read length matched the grid width), then refined
iteratively from confident assignments (labelled k-means).  Each cell gets the
best class, a margin (best - second correlation) and the runner-up.
Output: SCRATCH/knn.pkl {(k, puzzle, r, c): (best, score, second, score2)}"""
import pickle
import sys
import cv2
import numpy as np
from extract import SCRATCH, CANVAS

CLASSES = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ-')
SH = 2


def feat(canvas):
    f = cv2.GaussianBlur(canvas, (0, 0), 1.0)
    return f


def norm_rows(X):
    X = X - X.mean(1, keepdims=True)
    return X / (np.linalg.norm(X, axis=1, keepdims=True) + 1e-6)


def shifted(protos):
    """protos: (C, H, W) -> (C*S, H*W) with shifts."""
    out = []
    idx = []
    for ci, p in enumerate(protos):
        for dy in range(-SH, SH + 1):
            for dx in range(-SH, SH + 1):
                m = np.float32([[1, 0, dx], [0, 1, dy]])
                out.append(cv2.warpAffine(p, m, (CANVAS, CANVAS)).ravel())
                idx.append(ci)
    return norm_rows(np.array(out)), np.array(idx)


def score_all(X, protos):
    P, idx = shifted(protos)
    S = X @ P.T                       # (N, C*S)
    C = len(protos)
    best = np.full((X.shape[0], C), -2.0, np.float32)
    for ci in range(C):
        best[:, ci] = S[:, idx == ci].max(1)
    return best


def load():
    G = pickle.load(open(SCRATCH + '/cells.pkl', 'rb'))
    keys, feats = [], []
    for g in G:
        for r in range(g['R']):
            for c in range(g['K']):
                keys.append((g['k'], g['puzzle'], r, c))
                feats.append(feat(g['glyphs'][r, c]))
    F = np.array(feats)
    return G, keys, F


if __name__ == '__main__':
    G, keys, F = load()
    X = norm_rows(F.reshape(len(F), -1))
    rowlab, _ = pickle.load(open(SCRATCH + '/tess_rows.pkl', 'rb'))
    lab = np.array([rowlab.get(k, '?') for k in keys])
    # initial prototypes: mean of tesseract-labelled glyphs
    protos = []
    for ch in CLASSES:
        m = lab == ch
        print(ch, m.sum(), end='  ')
        protos.append(F[m].mean(0) if m.sum() else np.zeros((CANVAS, CANVAS), np.float32))
    print()
    protos = np.array(protos)
    for it in range(6):
        S = score_all(X, protos)
        o = np.argsort(-S, 1)
        b, s2 = o[:, 0], o[:, 1]
        sb = S[np.arange(len(S)), b]; ss = S[np.arange(len(S)), s2]
        margin = sb - ss
        agree = np.mean([CLASSES[b[i]] == lab[i] for i in range(len(lab)) if lab[i] != '?'])
        print('iter', it, 'agree with row-tess %.4f' % agree, 'low margin(<0.05)', int((margin < 0.05).sum()))
        # re-estimate prototypes from confident cells
        newp = []
        for ci, ch in enumerate(CLASSES):
            m = (b == ci) & (margin > 0.08)
            newp.append(F[m].mean(0) if m.sum() >= 3 else protos[ci])
        protos = np.array(newp)
    res = {keys[i]: (CLASSES[b[i]], float(sb[i]), CLASSES[s2[i]], float(ss[i])) for i in range(len(keys))}
    pickle.dump((res, protos), open(SCRATCH + '/knn.pkl', 'wb'))
    from collections import Counter
    print(Counter(CLASSES[x] for x in b))
