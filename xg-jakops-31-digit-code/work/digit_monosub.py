"""Is the string a simple substitution (each digit = one letter) of English or romanised Japanese/Korean?
Simulated annealing over injective digit->letter maps, scored by best word segmentation
(Norvig 50k unigram word list; unknown letters cost -10). Compared against shuffled-digit nulls.
Prints only scores (never candidate texts) unless the score beats every null.

Run: /opt/homebrew/bin/python3.11 -I work/digit_monosub.py <report_dir>
"""
import sys, os, math, random

R = sys.argv[1]
S = "3010283477292919182827789190318"
words = {}
for line in open(os.path.join(R, "work", "data", "count_1w_top50k.txt")):
    w, c = line.split()
    words[w.upper()] = int(c)
TOT = sum(words.values())
WLP = {w: math.log10(c / TOT) for w, c in words.items() if len(w) > 1 or w in ("A", "I")}
MAXW = 12


def seg_score(text):
    n = len(text)
    best = [-1e18] * (n + 1)
    best[0] = 0.0
    for i in range(n):
        b = best[i]
        if b <= -1e17:
            continue
        if b - 10 > best[i + 1]:
            best[i + 1] = b - 10
        for j in range(i + 1, min(n, i + MAXW) + 1):
            lp = WLP.get(text[i:j])
            if lp is not None and b + lp > best[j]:
                best[j] = b + lp
    return best[n]


LET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def anneal(s, rng, iters=40000):
    syms = sorted(set(s))
    key = dict(zip(syms, rng.sample(LET, len(syms))))
    dec = lambda k: "".join(k[c] for c in s)
    cur = seg_score(dec(key)); best = cur; bestk = dict(key)
    T0 = 0.12 * len(s) / 4
    for it in range(iters):
        T = T0 * (1 - it / iters) + 0.05
        k2 = dict(key)
        a = rng.choice(syms)
        if rng.random() < 0.5:
            b = rng.choice(syms)
            k2[a], k2[b] = k2[b], k2[a]
        else:
            used = set(k2.values())
            k2[a] = rng.choice([x for x in LET if x not in used] or [k2[a]])
        sc = seg_score(dec(k2))
        if sc >= cur or rng.random() < math.exp((sc - cur) / T):
            key, cur = k2, sc
            if cur > best:
                best, bestk = cur, dict(key)
    return best, bestk


def run(s, seed, restarts=8):
    rng = random.Random(seed)
    return max((anneal(s, rng) for _ in range(restarts)), key=lambda x: x[0])


# planted test: an English sentence of the same length using 8 letters, enciphered with a random digit key
plain = "SEETHESETRAINSATTENTIONANDSTATE"[:31]
pk = dict(zip(sorted(set(plain)), random.Random(5).sample("0123456789", len(set(plain)))))
planted = "".join(pk[c] for c in plain)
res = {}
res["planted English (8 letters, 31 long)"] = run(planted, 1)[0]
res["XG string"] = run(S, 2)
nulls = []
for i in range(10):
    l = list(S); random.Random(100 + i).shuffle(l)
    nulls.append(run("".join(l), 200 + i)[0])
with open(os.path.join(R, "results", "digit_monosub.txt"), "w") as f:
    line = "planted test score %.2f (true plaintext scores %.2f)" % (res["planted English (8 letters, 31 long)"], seg_score(plain))
    print(line); f.write(line + "\n")
    line = "XG string best score %.2f" % res["XG string"][0]
    print(line); f.write(line + "\n")
    line = "10 shuffled nulls: " + " ".join("%.2f" % x for x in sorted(nulls)) + "  (max %.2f)" % max(nulls)
    print(line); f.write(line + "\n")
    if res["XG string"][0] > max(nulls) + 3:
        k = res["XG string"][1]
        line = "beats nulls; key " + str(k)
        print(line); f.write(line + "\n")
    else:
        line = "XG string is NOT better than shuffled nulls -> no evidence of a digit-for-letter substitution of English"
        print(line); f.write(line + "\n")
