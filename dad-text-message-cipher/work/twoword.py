"""Two-word (and name) keys: every ordered pair of the N most frequent English words
(Wiktionary top list, src/wiki-100k_wiktionary_freq.txt) plus first names
(src/first-names_dominictarr.txt) alone, name+DAD style combos, as Vigenere / Beaufort /
Variant Beaufort / plaintext-autokey keys.  Prints scores/keys only.
usage: python3.11 twoword.py [N] [ciphertext] [tag]"""
import sys, re
import numpy as np
import lm, periodic
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2500
ct = sys.argv[2] if len(sys.argv) > 2 else lm.CT
tag = sys.argv[3] if len(sys.argv) > 3 else "ct"
C = lm.toi(ct)
words = []
seen = set()
for l in open("../src/wiki-100k_wiktionary_freq.txt", errors="ignore"):
    if l.startswith("#"): continue
    w = re.sub("[^A-Z]", "", l.upper())
    if w and w not in seen and (len(w) > 1 or w in ("A", "I")):
        seen.add(w); words.append(w)
    if len(words) >= N: break
names = sorted(set(re.sub("[^A-Z]", "", l.upper()) for l in open("../src/first-names_dominictarr.txt") if l.strip()))
keys = set(a + b for a in words for b in words)
for nm in names:
    for suf in ["", "DAD", "SDAD", "LOVESDAD", "ISTHEBEST"]:
        keys.add(nm + suf); keys.add("DAD" + nm) if suf == "" else None
keys = sorted(k for k in keys if 2 <= len(k) <= 40)
print("keys", len(keys), flush=True)
TOP = []
bylen = {}
for k in keys:
    bylen.setdefault(len(k), []).append(k)
for fam in ["vig", "beau", "varb", "pauto"]:
    for L, ks in bylen.items():
        for s in range(0, len(ks), 50000):
            ch = ks[s:s + 50000]
            K = np.frombuffer("".join(ch).encode(), dtype=np.uint8).reshape(len(ch), L).astype(np.int64) - 65
            sc = lm.score_batch(periodic.decrypt_many(fam, C, K))
            for j in np.argsort(-sc)[:3]:
                TOP.append((float(sc[j]), fam, ch[j]))
    print("done", fam, flush=True)
TOP.sort(reverse=True)
with open(f"../results/twoword_{tag}.tsv", "w") as f:
    f.write("score\tfamily\tkey\n")
    for r in TOP[:200]:
        f.write("%.1f\t%s\t%s\n" % r)
for r in TOP[:8]:
    print("%.1f\t%s\t%s" % r)
