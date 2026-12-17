"""How often does Playfair-prepared English (J->I, X between doubled letters inside a
digraph) contain >=2 digraph-aligned 'xyyx' 4-grams in 48 letters?  (Playfair maps such
plaintext to reversed cipher digraphs like JZ ZJ.)  Compared with uniform random text."""
import random, re
src = open("../src/en_corpus_tibia469.txt").read()
letters = re.sub("[^A-Z]", "", src.upper()).replace("J", "I")
def prep(s):
    out = []; i = 0
    while i < len(s):
        a = s[i]; b = s[i + 1] if i + 1 < len(s) else "X"
        if a == b: out += [a, "X"]; i += 1
        else: out += [a, b]; i += 2
    return "".join(out)
def aligned_abba(s):
    return sum(1 for i in range(0, len(s) - 3, 2) if s[i] == s[i + 3] and s[i + 1] == s[i + 2] and s[i] != s[i + 1])
rng = random.Random(8)
N = 200000; ge1 = ge2 = 0
for _ in range(N):
    i = rng.randrange(len(letters) - 80)
    t = prep(letters[i:i + 70])[:48]
    k = aligned_abba(t); ge1 += k >= 1; ge2 += k >= 2
print("Playfair-prepared English (N=%d): P(>=1 aligned xyyx)=%.4f  P(>=2)=%.5f" % (N, ge1 / N, ge2 / N))
