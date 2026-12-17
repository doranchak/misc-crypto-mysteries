"""Crib dragging for dad-style boasts under Vigenere / Beaufort / Variant Beaufort.
For every crib and offset: (1) key fragment scored as English (running-key / phrase
key test); (2) periodic consistency of the fragment for periods p <= len-3, and if
consistent the full decryption is scored.  Prints scores/keys only; candidate
plaintexts go to results/cribs_ct_plaintexts.txt."""
import sys
import numpy as np, lm
ct = sys.argv[1] if len(sys.argv) > 1 else lm.CT
tag = sys.argv[2] if len(sys.argv) > 2 else "ct"
C = lm.toi(ct)
CRIBS = """YOUCANT YOUCANNOT CANTSOLVE CANNOTSOLVE YOUWILLNEVER YOULLNEVER NEVERSOLVE NICETRY
YOURDAD YOURFATHER IAMYOURFATHER GOODLUCK HAHAHA HAHAHAHA SOLVETHIS CRACKTHIS DECODETHIS
SMARTERTHANYOU IMSMARTER IAMSMARTER BETTERLUCK NEXTTIME THISISYOURDAD LOVEDAD LOVEYOU
FROMDAD YOUWILLNEVERSOLVETHIS YOUCANTSOLVETHIS IFYOUCANREADTHIS IFYOUREADTHIS
CONGRATULATIONS WELLDONE GIVEUP TOOCLEVER TOOSMART GENIUS IMTHEBEST IAMTHEBEST
THEBESTDAD WORLDSBESTDAD BESTDADEVER LOSER NOOB HAHAGOODLUCK MERRYCHRISTMAS
HAPPYBIRTHDAY THEQUICKBROWNFOX YOUREAGENIUS THEANSWERIS PASSWORD ITSNOTAVIGENERE
NOTAVIGENERE KEEPTRYING TRYHARDER YOUWILLNEVERGETIT YOULLNEVERGETIT DADWINS DADISTHEBEST""".split()
famdec = {
    "vig": lambda c, k: (c - k) % 26, "beau": lambda c, k: (k - c) % 26,
    "varb": lambda c, k: (c + k) % 26}
famkey = {
    "vig": lambda c, p: (c - p) % 26, "beau": lambda c, p: (c + p) % 26,
    "varb": lambda c, p: (p - c) % 26}
res_frag, res_per = [], []
for crib in CRIBS:
    P = lm.toi(crib); L = P.size
    for pos in range(C.size - L + 1):
        for fam in famdec:
            k = famkey[fam](C[pos:pos + L], P)
            if L >= 6:
                res_frag.append((lm.score(lm.tos(k)), fam, crib, pos, lm.tos(k)))
            for p in range(1, L - 2):
                if all(k[i] == k[i + p] for i in range(L - p)):
                    key = np.zeros(p, dtype=np.int64)
                    for i in range(p):
                        key[(pos + i) % p] = k[i]
                    KK = key[np.arange(C.size) % p]
                    pt = lm.tos(famdec[fam](C, KK))
                    res_per.append((lm.score(pt), fam, crib, pos, p, lm.tos(key), pt))
                    break
res_frag.sort(reverse=True); res_per.sort(reverse=True)
with open(f"../results/cribs_{tag}.tsv", "w") as f, open(f"../results/cribs_{tag}_plaintexts.txt", "w") as g:
    f.write("# key fragments scored as English (running/phrase key test)\nscore\tfamily\tcrib\tpos\tkeyfrag\n")
    for r in res_frag[:40]:
        f.write("%.1f\t%s\t%s\t%d\t%s\n" % r)
    f.write("# periodic-consistent crib placements\nscore\tfamily\tcrib\tpos\tperiod\tkey\n")
    for r in res_per[:40]:
        f.write("%.1f\t%s\t%s\t%d\t%d\t%s\n" % r[:6])
    for r in res_per[:40]:
        g.write("%.1f\t%s\t%s\t%d\t%d\t%s\t%s\n" % r)
print("fragment-as-English best:", ["%.1f %s %s@%d" % r[:4] for r in res_frag[:5]])
print("periodic-consistent placements:", len(res_per), "best:", ["%.1f %s %s@%d p%d" % r[:5] for r in res_per[:5]])
