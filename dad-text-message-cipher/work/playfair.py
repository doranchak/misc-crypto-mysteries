"""Playfair, assuming a hand-made 5x5 square where the shared I/J cell may be written as
either letter (so the ciphertext J is read as I).  Two attacks:
  keywords : every dictionary word / name / two-word combination of the top-N words as
             keyword (keyword letters, then the rest of the alphabet), 5-gram score
  sa       : simulated annealing over the full 25! square (swaps, row/col swaps,
             reversals), several restarts
Prints scores/keys only; best plaintexts written to results/.
usage: python3.11 playfair.py keywords [N2] [ciphertext] [tag]
       python3.11 playfair.py sa [restarts] [ciphertext] [tag]"""
import sys, re, random, math
import numpy as np
import lm

A25 = "ABCDEFGHIKLMNOPQRSTUVWXYZ"


def square(keyword):
    seen = []
    for c in keyword.upper().replace("J", "I") + A25:
        if c in A25 and c not in seen:
            seen.append(c)
    return "".join(seen)


def to25(s):
    return np.array([A25.index(c) for c in s.upper().replace("J", "I") if c in A25], dtype=np.int64)


def decrypt_many(C, SQ):
    """C: (L,) indices into A25; SQ: (K,25) squares (cell -> letter idx).
    returns (K,L) plaintext letter indices into A25."""
    K = SQ.shape[0]
    POS = np.empty_like(SQ)
    POS[np.arange(K)[:, None], SQ] = np.arange(25)[None, :]
    a = POS[:, C[0::2]]; b = POS[:, C[1::2]]
    ra, ca, rb, cb = a // 5, a % 5, b // 5, b % 5
    same_r = ra == rb; same_c = ca == cb
    pa = np.where(same_r, ra * 5 + (ca - 1) % 5, np.where(same_c, ((ra - 1) % 5) * 5 + ca, ra * 5 + cb))
    pb = np.where(same_r, rb * 5 + (cb - 1) % 5, np.where(same_c, ((rb - 1) % 5) * 5 + cb, rb * 5 + ca))
    out = np.empty((K, C.size), dtype=np.int64)
    out[:, 0::2] = np.take_along_axis(SQ, pa, 1)
    out[:, 1::2] = np.take_along_axis(SQ, pb, 1)
    return out


MAP26 = np.array([lm.A.index(c) for c in A25])


def encrypt(pt, keyword):
    sq = square(keyword)
    p = [c for c in pt.upper().replace("J", "I") if c in A25]
    digr = []
    i = 0
    while i < len(p):
        a = p[i]; b = p[i + 1] if i + 1 < len(p) else "X"
        if a == b:
            digr.append((a, "X")); i += 1
        else:
            digr.append((a, b)); i += 2
    out = ""
    for a, b in digr:
        ia, ib = sq.index(a), sq.index(b)
        ra, ca, rb, cb = ia // 5, ia % 5, ib // 5, ib % 5
        if ra == rb:
            out += sq[ra * 5 + (ca + 1) % 5] + sq[rb * 5 + (cb + 1) % 5]
        elif ca == cb:
            out += sq[((ra + 1) % 5) * 5 + ca] + sq[((rb + 1) % 5) * 5 + cb]
        else:
            out += sq[ra * 5 + cb] + sq[rb * 5 + ca]
    return out


def score25(P):
    return lm.score_batch(MAP26[P])


def keyword_attack(ct, tag, N2):
    C = to25(ct)
    keys = set()
    for fn in ["/usr/share/dict/words", "/usr/share/dict/web2a", "/usr/share/dict/propernames",
               "../src/first-names_dominictarr.txt"]:
        for l in open(fn, errors="ignore"):
            w = re.sub("[^A-Z]", "", l.upper())
            if w: keys.add(w)
    top = []
    for l in open("../src/wiki-100k_wiktionary_freq.txt", errors="ignore"):
        if l.startswith("#"): continue
        w = re.sub("[^A-Z]", "", l.upper())
        if w and w not in top: top.append(w)
        if len(top) >= N2: break
    keys.update(a + b for a in top for b in top)
    keys.update("DAD DADDY FATHER IAMYOURFATHER PLAYFAIR SECRET PASSWORD CIPHER YOURDAD".split())
    sqs = sorted(set(square(k) for k in keys))
    print("keywords", len(keys), "distinct squares", len(sqs), flush=True)
    best = []
    for s in range(0, len(sqs), 100000):
        ch = sqs[s:s + 100000]
        SQ = np.array([[A25.index(c) for c in q] for q in ch], dtype=np.int64)
        sc = score25(decrypt_many(C, SQ))
        for j in np.argsort(-sc)[:5]:
            best.append((float(sc[j]), ch[j]))
    best.sort(reverse=True)
    with open(f"../results/playfair_keywords_{tag}.tsv", "w") as f:
        f.write("score\tsquare\n")
        for r in best[:50]:
            f.write("%.1f\t%s\n" % r)
    for r in best[:5]:
        print("%.1f\t%s" % r)


def sa_attack(ct, tag, restarts):
    C = to25(ct)
    rng = random.Random(1)
    allbest = (-1, None)
    for rs in range(restarts):
        key = list(range(25)); rng.shuffle(key)
        cur = float(score25(decrypt_many(C, np.array([key])))[0])
        best = (cur, key[:])
        T0, T1, iters = 12.0, 0.3, 60000
        for it in range(iters):
            T = T0 * (T1 / T0) ** (it / iters)
            k = key[:]
            m = rng.random()
            if m < 0.8:
                i, j = rng.sample(range(25), 2); k[i], k[j] = k[j], k[i]
            elif m < 0.88:
                i, j = rng.sample(range(5), 2)
                for c in range(5): k[i * 5 + c], k[j * 5 + c] = k[j * 5 + c], k[i * 5 + c]
            elif m < 0.96:
                i, j = rng.sample(range(5), 2)
                for r in range(5): k[r * 5 + i], k[r * 5 + j] = k[r * 5 + j], k[r * 5 + i]
            else:
                k = k[::-1]
            s = float(score25(decrypt_many(C, np.array([k])))[0])
            if s >= cur or rng.random() < math.exp((s - cur) / T):
                key, cur = k, s
                if cur > best[0]: best = (cur, key[:])
        print("restart", rs, "best %.1f" % best[0], "".join(A25[x] for x in best[1]), flush=True)
        if best[0] > allbest[0]: allbest = best
    sq = "".join(A25[x] for x in allbest[1])
    pt = lm.tos(MAP26[decrypt_many(C, np.array([allbest[1]]))[0]])
    with open(f"../results/playfair_sa_{tag}.txt", "w") as f:
        f.write("%.1f\t%s\t%s\n" % (allbest[0], sq, pt))
    return allbest[0], sq, pt


if __name__ == "__main__":
    mode = sys.argv[1]
    arg = int(sys.argv[2]) if len(sys.argv) > 2 else (2000 if mode == "keywords" else 8)
    ct = sys.argv[3] if len(sys.argv) > 3 else lm.CT
    tag = sys.argv[4] if len(sys.argv) > 4 else "ct"
    if mode == "keywords":
        keyword_attack(ct, tag, arg)
    else:
        sc, sq, pt = sa_attack(ct, tag, arg)
        print("best %.1f %s" % (sc, sq))
