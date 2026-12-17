"""Hill 3x3: rank all 26^3 decryption rows by English letter log-frequency, then score
every ordered triple of the top-K rows with 5-grams (invertible matrices only).
usage: python3.11 hill3top.py [ciphertext] [tag] [K]"""
import sys, itertools
import numpy as np
import lm
ct = sys.argv[1] if len(sys.argv) > 1 else lm.CT
tag = sys.argv[2] if len(sys.argv) > 2 else "ct"
K = int(sys.argv[3]) if len(sys.argv) > 3 else 300
EF = np.log(np.array([8.2, 1.5, 2.8, 4.3, 12.7, 2.2, 2.0, 6.1, 7.0, 0.15, 0.77, 4.0, 2.4,
                      6.7, 7.5, 1.9, 0.095, 6.0, 6.3, 9.1, 2.8, 0.98, 2.4, 0.15, 2.0, 0.074]) / 100)
T = lm.table()
r = np.array(list(itertools.product(range(26), repeat=3)))
out = []
for off in (0, 1):
    C = (lm.toi(ct) + off) % 26
    rp = (r @ C.reshape(-1, 3).T) % 26
    lf = EF[(rp - off) % 26].sum(axis=1)
    lf[np.all(r % 2 == 0, axis=1) | np.all(r % 13 == 0, axis=1)] = -1e9
    top = np.argsort(-lf)[:K]
    R = (rp[top] - off) % 26                       # (K,16)
    best = []
    jj, kk = np.meshgrid(np.arange(K), np.arange(K), indexing="ij")
    jj = jj.ravel(); kk = kk.ravel()
    for i in range(K):
        P = np.empty((K * K, C.size), dtype=np.int64)
        P[:, 0::3] = R[i][None, :]; P[:, 1::3] = R[jj]; P[:, 2::3] = R[kk]
        sc = lm.score_batch(P)
        for t in np.argsort(-sc)[:3]:
            M = np.stack([r[top[i]], r[top[jj[t]]], r[top[kk[t]]]])
            det = int(round(np.linalg.det(M.astype(float)))) % 26
            if det % 2 and det % 13:
                best.append((float(sc[t]), off, M.ravel().tolist()))
    best.sort(reverse=True)
    out += best[:5]
    print("offset", off, [(round(s, 1), m) for s, o, m in best[:3]], flush=True)
with open(f"../results/hill3top_{tag}.tsv", "w") as f:
    f.write("score\tnumbering_offset\tdecryption_matrix_rowwise\n")
    for s, o, m in out:
        f.write(f"{s:.1f}\t{o}\t{' '.join(map(str, m))}\n")
