"""Signal 6 key search: the ledger entry LWMB ZWAS XBFE JXZT WYGR ELTF comes with no stated key.
Try every word of a 50k English word list (3-14 letters), plus every answer, answer word and word pair
from the trail, as the key of Vigenere, Beaufort, variant Beaufort and Vigenere autokey. Score each
decryption by mean log10 quadgram probability (table built from two English corpora in this repo).
Prints and writes keys and scores only (plus the winner's plaintext): results/signal6_keysearch.txt.
"""
import os, re, itertools
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT)
CORPORA = [os.path.join(REPO, "random-email-i-received", "work", "en_corpus.txt"), os.path.join(REPO, "mock-trial-cipher", "work", "corpus_clean.txt")]
WORDS = os.path.join(REPO, "random-email-i-received", "work", "words_top50k.txt")
s = re.sub("[^A-Z]", "", "".join(open(f).read() for f in CORPORA).upper())
a = np.frombuffer(s.encode(), np.uint8).astype(np.int64) - 65
cnt = np.bincount(((a[:-3] * 26 + a[1:-2]) * 26 + a[2:-1]) * 26 + a[3:], minlength=26 ** 4) + 0.5
Q = np.log10(cnt / cnt.sum())
def score(p): return float(Q[((p[:-3] * 26 + p[1:-2]) * 26 + p[2:-1]) * 26 + p[3:]].mean())
enc = lambda t: np.frombuffer(t.encode(), np.uint8).astype(np.int64) - 65
CT = enc("LWMBZWASXBFEJXZTWYGRELTF"); n = len(CT)
words = [w.strip().upper() for w in open(WORDS) if w.strip().isalpha() and 3 <= len(w.strip()) <= 14]
trail = ["TULIP RADIATOR", "COPPER KETTLE", "VELVET ANCHOR ORCHID NICKEL", "WALNUT TROMBONE FJORD",
         "THE FERRY LEAVES WHEN THE FOG IS THIN", "THE BAKER HIDES A COIN IN EVERY LOAF", "PEBBLE", "HARVEST", "BADGE", "PLOVER", "LEAVESTHIN"]
extra = set()
for t in trail:
    w = t.split(); extra.add("".join(w)); extra.update(w)
    extra.update(w[i] + w[j] for i, j in itertools.permutations(range(len(w)), 2))
keys = list(dict.fromkeys(words + sorted(extra)))
res = []
for key in keys:
    K = np.resize(enc(key), n)
    res += [(score((CT - K) % 26), "Vigenere", key), (score((K - CT) % 26), "Beaufort", key), (score((CT + K) % 26), "variant Beaufort", key)]
    ks = list(enc(key)); p = np.zeros(n, np.int64)
    for i in range(n): p[i] = (CT[i] - ks[i]) % 26; ks.append(p[i])
    res.append((score(p), "Vigenere autokey", key))
res.sort(reverse=True)
ref = score(enc("THEBAKERHIDESACOININEVERYLOAF")); base = score(CT)
lines = [f"{len(keys)} keys x 4 ciphers = {len(res)} decryptions scored (mean log10 quadgram probability)",
         f"reference: English sentence (signal 5 answer) {ref:.3f}; the ciphertext itself {base:.3f}", "", "top 12:"]
lines += [f"{sc:8.3f}  {kind:17s} {key}" for sc, kind, key in res[:12]]
sc, kind, key = res[0]; K = np.resize(enc(key), n)
lines += ["", f"winner {key} ({kind}), lead over #2: {sc - res[1][0]:.3f}",
          "plaintext: " + "".join(chr(c + 65) for c in (CT - K) % 26)]
open(os.path.join(ROOT, "results", "signal6_keysearch.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
