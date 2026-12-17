"""Bifid (Delastelle) keyword attack: 5x5 keyword squares (I/J merged, CT J read as I),
periods 0 (whole message), 2..12 and 16, 24; every dictionary word/name/first name as
keyword.  Prints scores/keys only.
usage: python3.11 bifid.py [ciphertext] [tag]"""
import sys, re
import numpy as np
import lm, playfair
ct = sys.argv[1] if len(sys.argv) > 1 else lm.CT
tag = sys.argv[2] if len(sys.argv) > 2 else "ct"
C = playfair.to25(ct)
n = C.size
def decrypt_many(C, SQ, period):
    K = SQ.shape[0]
    POS = np.empty_like(SQ); POS[np.arange(K)[:, None], SQ] = np.arange(25)[None, :]
    cp = POS[:, C]                      # (K,n) cell indices
    r, c = cp // 5, cp % 5
    out = np.empty((K, n), dtype=np.int64)
    per = n if period == 0 else period
    for s in range(0, n, per):
        L = min(per, n - s)
        seq = np.empty((K, 2 * L), dtype=np.int64)
        seq[:, 0::2] = r[:, s:s + L]; seq[:, 1::2] = c[:, s:s + L]
        rows, cols = seq[:, :L], seq[:, L:]
        out[:, s:s + L] = np.take_along_axis(SQ, rows * 5 + cols, 1)
    return out
def encrypt(pt, kw, period):
    sq = playfair.square(kw); p = [sq.index(ch) for ch in pt.upper().replace("J", "I") if ch in sq]
    per = len(p) if period == 0 else period; out = ""
    for s in range(0, len(p), per):
        blk = p[s:s + per]; seq = [x // 5 for x in blk] + [x % 5 for x in blk]
        out += "".join(sq[seq[2 * i] * 5 + seq[2 * i + 1]] for i in range(len(blk)))
    return out
if __name__ == "__main__":
    keys = set()
    for fn in ["/usr/share/dict/words", "/usr/share/dict/web2a", "/usr/share/dict/propernames", "../src/first-names_dominictarr.txt"]:
        for l in open(fn, errors="ignore"):
            w = re.sub("[^A-Z]", "", l.upper())
            if w: keys.add(w)
    sqs = sorted(set(playfair.square(k) for k in keys))
    SQall = np.array([[playfair.A25.index(ch) for ch in q] for q in sqs], dtype=np.int64)
    TOP = []
    for period in [0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 16, 24]:
        for s in range(0, len(sqs), 100000):
            sc = playfair.score25(decrypt_many(C, SQall[s:s + 100000], period))
            j = int(np.argmax(sc)); TOP.append((float(sc[j]), period, sqs[s + j]))
    TOP.sort(reverse=True)
    with open(f"../results/bifid_{tag}.tsv", "w") as f:
        f.write("score\tperiod\tsquare\n")
        for r in TOP[:50]: f.write("%.1f\t%d\t%s\n" % r)
    for r in TOP[:4]: print("%.1f\tperiod %d\t%s" % r)
