"""Dictionary-key attack: every word/name/compound in the macOS word lists (plus a few
dad-themed phrases) as key for Vigenere, Beaufort, Variant Beaufort, Porta,
plaintext-autokey and ciphertext-autokey; plus Gronsfeld keys from calendar dates.
Writes top hits per family to results/dictkeys_top.tsv (score, family, key) and the
plaintexts of the top few to results/dictkeys_top_plaintexts.txt.

usage: python3.11 dictkeys.py [ciphertext]   (default: the dad ciphertext)
"""
import sys, re, datetime
import numpy as np
import lm, periodic

ct = sys.argv[1] if len(sys.argv) > 1 else lm.CT
tag = sys.argv[2] if len(sys.argv) > 2 else "ct"
C = lm.toi(ct)

keys = set()
for fn in ["/usr/share/dict/words", "/usr/share/dict/web2a", "/usr/share/dict/propernames"]:
    for line in open(fn, errors="ignore"):
        w = re.sub("[^A-Z]", "", line.upper())
        if 1 <= len(w) <= 30:
            keys.add(w)
extra = """DAD DADDY FATHER POPS PAPA DADDYCOOL IAMYOURFATHER YOURDAD YOURFATHER
SECRET PASSWORD CIPHER KEY CODE VIGENERE CAESAR SMARTER CLEVER GENIUS NICETRY
HAHA LOL BANTER CHEEKY SMUG COCKY CANTSOLVEIT YOUCANTSOLVEIT GOODLUCK MERRYCHRISTMAS
CHRISTMAS XMAS SANTA FAMILY SON DAUGHTER MUM MOM MUMMY ENGLAND BRITAIN LONDON
PLAYFAIR ENIGMA BLETCHLEY TURING WINDOWS APPLE IPHONE ANDROID WHATSAPP""".split()
keys.update(extra)
keys = sorted(keys)
print("word keys:", len(keys), flush=True)

# Gronsfeld (digit keys A=0..J=9) from dates 1940-2026 in several formats
dates = set()
d = datetime.date(1940, 1, 1)
while d <= datetime.date(2026, 12, 31):
    for f in ["%d%m%Y", "%m%d%Y", "%Y%m%d", "%d%m%y", "%m%d%y", "%y%m%d"]:
        dates.add(d.strftime(f))
    d += datetime.timedelta(days=1)
for n in range(10000):           # every 1-4 digit number too
    dates.add(str(n)); dates.add("%04d" % n)
gkeys = sorted("".join("ABCDEFGHIJ"[int(c)] for c in s) for s in dates)
print("gronsfeld keys:", len(gkeys), flush=True)

TOP = []


def run(fam, klist, label):
    bylen = {}
    for k in klist:
        bylen.setdefault(len(k), []).append(k)
    for p, ks in bylen.items():
        for s in range(0, len(ks), 20000):
            chunk = ks[s:s + 20000]
            K = np.array([[ord(c) - 65 for c in k] for k in chunk], dtype=np.int64)
            P = periodic.decrypt_many(fam, C, K)
            sc = lm.score_batch(P)
            for i in np.argsort(-sc)[:5]:
                TOP.append((float(sc[i]), fam, label, chunk[i], lm.tos(P[i])))


for fam in ["vig", "beau", "varb", "porta", "pauto", "cauto"]:
    run(fam, keys, "word")
    if fam in ("vig", "beau", "varb", "pauto"):
        run(fam, gkeys, "gronsfeld")
    print("done", fam, flush=True)

TOP.sort(reverse=True)
with open(f"../results/dictkeys_{tag}_top.tsv", "w") as f, open(f"../results/dictkeys_{tag}_top_plaintexts.txt", "w") as g:
    f.write("score\tfamily\tkeytype\tkey\n")
    for sc, fam, lab, k, pt in TOP[:300]:
        f.write(f"{sc:.1f}\t{fam}\t{lab}\t{k}\n")
    for sc, fam, lab, k, pt in TOP[:40]:
        g.write(f"{sc:.1f}\t{fam}\t{k}\t{pt}\n")
for sc, fam, lab, k, pt in TOP[:15]:
    print(f"{sc:.1f}\t{fam}\t{lab}\t{k}")
