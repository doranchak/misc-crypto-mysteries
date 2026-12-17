"""Periodic polyalphabetic attack (Vigenere / Beaufort / Variant Beaufort / Porta /
plaintext-autokey / ciphertext-autokey) by coordinate ascent with random restarts,
scored with the AZdecrypt 5-gram table.  Prints only scores and keys.

usage: python3.11 periodic.py [maxperiod] [restarts]  -> results/periodic_ct.tsv
       python3.11 periodic.py control                  -> results/periodic_controls.tsv
"""
import sys, random
import numpy as np
import lm

FAM = ["vig", "beau", "varb", "porta", "pauto", "cauto"]


def porta_tab():
    # standard Porta: 13 alphabets, key pair (AB,CD,...) -> index k//2
    t = np.zeros((13, 26), dtype=np.int64)
    for k in range(13):
        for p in range(26):
            if p < 13:
                t[k, p] = 13 + (p + k) % 13
            else:
                t[k, p] = (p - 13 - k) % 13
    return t


PT = porta_tab()


def decrypt_many(fam, C, K):
    """C: (L,) cipher ints; K: (N,p) keys -> (N,L) plaintexts."""
    N, p = K.shape
    L = C.size
    if fam in ("vig", "beau", "varb", "porta"):
        KK = K[:, np.arange(L) % p]
        if fam == "vig":
            return (C[None, :] - KK) % 26
        if fam == "beau":
            return (KK - C[None, :]) % 26
        if fam == "varb":
            return (C[None, :] + KK) % 26
        return PT[KK // 2, np.broadcast_to(C, KK.shape)]  # Porta is reciprocal
    if fam == "cauto":   # key = primer + ciphertext (Vigenere)
        out = np.empty((N, L), dtype=np.int64)
        out[:, :p] = (C[None, :p] - K) % 26
        if L > p:
            out[:, p:] = (C[p:] - C[:-p])[None, :] % 26
        return out
    if fam == "pauto":   # key = primer + plaintext (Vigenere)
        out = np.empty((N, L), dtype=np.int64)
        out[:, :p] = (C[None, :p] - K) % 26
        for i in range(p, L):
            out[:, i] = (C[i] - out[:, i - p]) % 26
        return out
    raise ValueError(fam)


def encrypt(fam, P, key):
    P = lm.toi(P); K = lm.toi(key); p = K.size; L = P.size
    if fam == "vig":
        return lm.tos((P + K[np.arange(L) % p]) % 26)
    if fam == "beau":
        return lm.tos((K[np.arange(L) % p] - P) % 26)
    if fam == "varb":
        return lm.tos((P - K[np.arange(L) % p]) % 26)
    if fam == "porta":
        return lm.tos(PT[K[np.arange(L) % p] // 2, P])
    if fam == "pauto":
        KK = np.concatenate([K, P])[:L]
        return lm.tos((P + KK) % 26)
    if fam == "cauto":
        out = []
        for i in range(L):
            k = K[i] if i < p else out[i - p]
            out.append((P[i] + k) % 26)
        return lm.tos(out)


def solve(fam, ct, p, restarts=30, rng=None):
    rng = rng or random.Random(0)
    C = lm.toi(ct)
    best = (-1, None)
    nval = 26
    for r in range(restarts):
        key = np.array([rng.randrange(26) for _ in range(p)], dtype=np.int64)
        cur = lm.score_batch(decrypt_many(fam, C, key[None, :]))[0]
        improved = True
        while improved:
            improved = False
            for j in rng.sample(range(p), p):
                K = np.repeat(key[None, :], nval, axis=0)
                K[:, j] = np.arange(nval)
                s = lm.score_batch(decrypt_many(fam, C, K))
                b = int(np.argmax(s))
                if s[b] > cur + 1e-9:
                    cur = s[b]; key = K[b].copy(); improved = True
            # pairwise move on two random positions (helps escape)
            if not improved and p >= 2:
                for _ in range(3):
                    j1, j2 = rng.sample(range(p), 2)
                    K = np.repeat(key[None, :], 676, axis=0)
                    K[:, j1] = np.repeat(np.arange(26), 26)
                    K[:, j2] = np.tile(np.arange(26), 26)
                    s = lm.score_batch(decrypt_many(fam, C, K))
                    b = int(np.argmax(s))
                    if s[b] > cur + 1e-9:
                        cur = s[b]; key = K[b].copy(); improved = True
                        break
        if cur > best[0]:
            best = (cur, key.copy())
    sc, key = best
    pt = lm.tos(decrypt_many(fam, C, key[None, :])[0])
    return sc, lm.tos(key), pt


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "control":
        ctrls = [l.strip() for l in open("controls.txt") if l.strip()]
        rng = random.Random(7)
        with open("../results/periodic_controls.tsv", "w") as f:
            f.write("family\tperiod\tcontrol\tbest_score\ttrue_score\trecovered_frac\n")
            for fam in FAM:
                for p in [1, 2, 3, 4, 5, 6, 7, 8, 10, 12]:
                    hits = 0; n = 0
                    for ci in range(6):
                        P = ctrls[(ci * 7 + p) % len(ctrls)]
                        key = "".join(rng.choice(lm.A) for _ in range(p))
                        C = encrypt(fam, P, key)
                        sc, k, pt = solve(fam, C, p, restarts=15, rng=random.Random(ci))
                        frac = sum(a == b for a, b in zip(pt, P)) / len(P)
                        hits += frac >= 0.8; n += 1
                        f.write(f"{fam}\t{p}\t{ci}\t{sc:.1f}\t{lm.score(P):.1f}\t{frac:.2f}\n")
                    print(fam, p, f"solved {hits}/{n}", flush=True)
    else:
        maxp = int(sys.argv[1]) if len(sys.argv) > 1 else 24
        rs = int(sys.argv[2]) if len(sys.argv) > 2 else 30
        with open("../results/periodic_ct.tsv", "w") as f, open("../results/periodic_ct_plaintexts.txt", "w") as g:
            f.write("family\tperiod\tbest_score\tkey\n")
            for fam in FAM:
                for p in range(1, maxp + 1):
                    sc, k, pt = solve(fam, lm.CT, p, restarts=rs)
                    f.write(f"{fam}\t{p}\t{sc:.1f}\t{k}\n"); f.flush()
                    g.write(f"{fam}\t{p}\t{sc:.1f}\t{k}\t{pt}\n"); g.flush()
                    print(fam, p, round(sc, 1), k, flush=True)
