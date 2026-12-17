"""Generalised dictionary-key attack: P = s1*C + s2*K + n (mod 26) for s1,s2 in {+1,-1}
and every global shift n.  Covers Vigenere/Beaufort/Variant with A=0 or A=1 key
numbering, Caesar-then-Vigenere, Atbash-then-Vigenere, Vigenere-then-Atbash, etc.
Keys: all macOS dictionary words, proper names, first names.  Prints scores/keys only.
usage: python3.11 dictshift.py [ciphertext] [tag]"""
import sys, re
import numpy as np
import lm
ct = sys.argv[1] if len(sys.argv) > 1 else lm.CT
tag = sys.argv[2] if len(sys.argv) > 2 else "ct"
C = lm.toi(ct)
keys = set()
for fn in ["/usr/share/dict/words", "/usr/share/dict/web2a", "/usr/share/dict/propernames", "../src/first-names_dominictarr.txt"]:
    for l in open(fn, errors="ignore"):
        w = re.sub("[^A-Z]", "", l.upper())
        if 1 <= len(w) <= 30: keys.add(w)
bylen = {}
for k in sorted(keys): bylen.setdefault(len(k), []).append(k)
TOP = []
for s1 in (1, -1):
    for s2 in (1, -1):
        for L, ks in bylen.items():
            K = np.frombuffer("".join(ks).encode(), dtype=np.uint8).reshape(len(ks), L).astype(np.int64) - 65
            base = (s1 * C[None, :] + s2 * K[:, np.arange(C.size) % L]) % 26
            for n in range(26):
                sc = lm.score_batch((base + n) % 26)
                j = int(np.argmax(sc))
                TOP.append((float(sc[j]), s1, s2, n, ks[j]))
TOP.sort(reverse=True)
with open(f"../results/dictshift_{tag}.tsv", "w") as f:
    f.write("score\ts1(C)\ts2(K)\tshift\tkey\n")
    for r in TOP[:100]: f.write("%.1f\t%d\t%d\t%d\t%s\n" % r)
for r in TOP[:5]: print("%.1f\tP=%+dC%+dK+%d\t%s" % r)
