"""Hill 3x3 by coordinate ascent over whole rows of the decryption matrix
(each step tries all 26^3 rows for one row slot, 5-gram score), random restarts.
usage: python3.11 hill3ca.py [ciphertext] [tag]"""
import sys, itertools, random
import numpy as np
import lm
ct = sys.argv[1] if len(sys.argv) > 1 else lm.CT
tag = sys.argv[2] if len(sys.argv) > 2 else "ct"
res = []
for off in (0, 1):
    C = (lm.toi(ct) + off) % 26
    B3 = C.reshape(-1, 3)
    r = np.array(list(itertools.product(range(26), repeat=3)))
    rp = (r @ B3.T) % 26
    rng = random.Random(3)
    best = (-1, None)
    for rs in range(40):
        rows = [rng.randrange(17576) for _ in range(3)]
        cur = -1
        while True:
            imp = False
            for slot in range(3):
                P = np.empty((17576, C.size), dtype=np.int64)
                for s2 in range(3):
                    P[:, s2::3] = rp[rows[s2]][None, :] if s2 != slot else rp
                sc = lm.score_batch((P - off) % 26)
                b = int(np.argmax(sc))
                if sc[b] > cur + 1e-9:
                    cur = sc[b]; rows[slot] = b; imp = True
            if not imp:
                break
        M = r[rows]
        det = int(round(np.linalg.det(M.astype(float)))) % 26
        if det % 2 and det % 13 and cur > best[0]:
            best = (cur, M.ravel().tolist())
    res.append((off, best[0], best[1]))
    print("hill3-ca offset", off, "score", round(best[0], 1), "matrix", best[1], flush=True)
with open(f"../results/hill3ca_{tag}.tsv", "w") as f:
    f.write("numbering_offset\tscore\tdecryption_matrix_rowwise\n")
    for off, sc, m in res:
        f.write(f"{off}\t{sc:.1f}\t{' '.join(map(str, m))}\n")
