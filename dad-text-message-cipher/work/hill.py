"""Hill cipher attacks.
 2x2: exhaustive over all 26^4 decryption matrices (invertible mod 26), 5-gram score.
 3x3: each row of the decryption matrix scored independently by English letter
      log-frequency (26^3 rows), top rows combined and rescored with 5-grams.
Also tests the A=1..Z=26 (i.e. A=1, Z=0) letter numbering variant.
usage: python3.11 hill.py [ciphertext] [tag]
"""
import sys, itertools
import numpy as np
import lm

ct = sys.argv[1] if len(sys.argv) > 1 else lm.CT
tag = sys.argv[2] if len(sys.argv) > 2 else "ct"
EF = np.log(np.array([8.2, 1.5, 2.8, 4.3, 12.7, 2.2, 2.0, 6.1, 7.0, 0.15, 0.77, 4.0, 2.4,
                      6.7, 7.5, 1.9, 0.095, 6.0, 6.3, 9.1, 2.8, 0.98, 2.4, 0.15, 2.0, 0.074]) / 100)
out = []
for off in (0, 1):          # 0: A=0..Z=25 ; 1: A=1..Y=25, Z=0
    C = (lm.toi(ct) + off) % 26
    # ---- 2x2
    B = C.reshape(-1, 2)
    v = np.arange(26)
    a, b = np.meshgrid(v, v, indexing="ij")
    a = a.ravel(); b = b.ravel()                      # row candidates (676)
    rowp = (a[:, None] * B[None, :, 0] + b[:, None] * B[None, :, 1]) % 26   # (676, 24)
    det_ok = []
    best = []
    for i in range(676):
        r1 = rowp[i]
        P = np.empty((676, C.size), dtype=np.int64)
        P[:, 0::2] = r1[None, :]
        P[:, 1::2] = rowp
        det = (a[i] * b - b[i] * a) % 26
        okm = (det % 2 == 1) & (det % 13 != 0)
        P = (P - off) % 26
        sc = lm.score_batch(P)
        sc[~okm] = -1
        j = int(np.argmax(sc))
        best.append((float(sc[j]), (a[i], b[i], a[j], b[j])))
    best.sort(reverse=True)
    for sc, m in best[:5]:
        out.append(("hill2", off, sc, m))
    # ---- 3x3
    B3 = C.reshape(-1, 3)
    r = np.array(list(itertools.product(range(26), repeat=3)))        # 17576
    rp = (r @ B3.T) % 26                                                # (17576, 16)
    lf = EF[(rp - off) % 26].sum(axis=1)
    bad = np.all(r % 2 == 0, axis=1) | np.all(r % 13 == 0, axis=1)
    lf[bad] = -1e9
    top = np.argsort(-lf)[:80]
    cand = []
    for i, j, k in itertools.product(top, top, top):
        cand.append((i, j, k))
    cand = np.array(cand)
    P = np.empty((len(cand), C.size), dtype=np.int64)
    P[:, 0::3] = rp[cand[:, 0]]; P[:, 1::3] = rp[cand[:, 1]]; P[:, 2::3] = rp[cand[:, 2]]
    sc = lm.score_batch((P - off) % 26)
    M = r[cand]                                   # (n,3,3)
    det = np.round(np.linalg.det(M.astype(float))).astype(np.int64) % 26
    sc[(det % 2 == 0) | (det % 13 == 0)] = -1
    for t in np.argsort(-sc)[:5]:
        out.append(("hill3", off, float(sc[t]), tuple(r[cand[t]].ravel())))

with open(f"../results/hill_{tag}.tsv", "w") as f:
    f.write("type\tnumbering_offset\tscore\tdecryption_matrix_rowwise\n")
    for t, off, sc, m in out:
        f.write(f"{t}\t{off}\t{sc:.1f}\t{' '.join(map(str, m))}\n")
        print(t, off, round(sc, 1), m)
