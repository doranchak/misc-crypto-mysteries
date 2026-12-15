"""Inputs for the homophonic test of Thomas Ernst's number-cipher reading:
the number streams of ads 4, 3+4 and all five ads, and same-sized controls
(English prose enciphered homophonically with the same number of distinct symbols)."""
import os, sys, random, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from numstream import stream
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "homophonic")
src = sys.argv[1]   # plain English prose (Project Gutenberg 1661, header/footer stripped below)
txt = open(src, encoding="utf-8", errors="ignore").read()
a = txt.find("*** START"); b = txt.find("*** END")
txt = re.sub(r"[^A-Za-z]", "", txt[a:b][2000:]).upper()
S = {k: stream(k)[0] for k in range(1, 6)}
sets = {"ad4": S[4], "ad3_4": S[3] + S[4], "all5": S[1] + S[2] + S[3] + S[4] + S[5]}
FREQ = "ETAOINSHRDLCUMWFGYPBVKJXQZ"
random.seed(7)
for name, nums in sets.items():
    open(os.path.join(OUT, f"{name}.txt"), "w").write(" ".join(map(str, nums)) + "\n")
    open(os.path.join(OUT, f"{name}_rev.txt"), "w").write(" ".join(map(str, nums[::-1])) + "\n")
    L, Sy = len(nums), len(set(nums))
    for c in range(3):
        st = random.randrange(0, len(txt) - L)
        pt = txt[st:st + L]
        cnt = collections.Counter(pt)
        # homophones per letter proportional to frequency, >= 1 for letters present, total = Sy
        letters = [l for l in FREQ if cnt[l]]
        alloc = {l: 1 for l in letters}
        while sum(alloc.values()) < Sy:
            l = max(letters, key=lambda l: cnt[l] / alloc[l]); alloc[l] += 1
        syms = list(range(1, sum(alloc.values()) + 1)); random.shuffle(syms)
        key = {}; i = 0
        for l in letters: key[l] = syms[i:i + alloc[l]]; i += alloc[l]
        ct = [random.choice(key[ch]) for ch in pt]
        open(os.path.join(OUT, f"{name}_ctl{c}.txt"), "w").write(" ".join(map(str, ct)) + "\n")
        open(os.path.join(OUT, f"{name}_ctl{c}.truth"), "w").write(pt + "\n")
    print(name, "L", L, "distinct", Sy, "L/S", round(L / Sy, 2))
