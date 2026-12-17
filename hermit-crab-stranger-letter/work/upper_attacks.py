"""Try to read the upper-right triangle as a second message.
For many reading orders x many keys, score the decryption with English
quadgrams and report the best scores next to two baselines:
  - the poem triangle (real English, same scorer)
  - the same upper-triangle numbers shuffled at random (no message),
    searched with exactly the same number of trials
Usage: upper_attacks.py QUADGRAMS.npy"""
import os, sys, random
import numpy as np
from common import load_grid, num2let, upper_cells, lower_diagonals, RES, NR, NC, A

lp = np.load(sys.argv[1])
LPF = lp.reshape(-1)
g = load_grid()
U = set(upper_cells())


def score(s):
    a = np.array([ord(ch) - 65 for ch in s if ch.isalpha()])
    idx = ((a[:-3] * 26 + a[1:-2]) * 26 + a[2:-1]) * 26 + a[3:]
    return float(LPF[idx].mean())


from orders import orders  # 15 reading orders of the 118 filled cells

# ---- keys (added to / subtracted from the 1=H decoding, then 26 extra shifts) ----
keys = {"no key (plain Caesar)": [0]}
for w in ["HERMITCRAB", "HERMIT", "CRAB", "PIRATE", "JOLLYROGER", "STRANGER", "SHELL", "HOME",
          "ETERNALHOME", "SADPMQZ", "VADPMQZ", "GPXZ"]:
    keys["Vigenere " + w] = [A.index(ch) for ch in w]
keys["box labels 26,9,17,19"] = [26, 9, 17, 19]
keys["box labels 19,17,9,26"] = [19, 17, 9, 26]
keys["clock 1,24,11,6,2,13,22,11,20,21"] = [1, 24, 11, 6, 2, 13, 22, 11, 20, 21]
keys["boxes by spoke 25,26,12,7..10,3..5,14..19"] = [25, 26, 12, 7, 8, 9, 10, 3, 4, 5, 14, 15, 16, 17, 18, 19]
keys["boxes by ring 25,12,7,3,14,26,8,4,15,9,5,16,10,17,18,19"] = [25, 12, 7, 3, 14, 26, 8, 4, 15, 9, 5, 16, 10, 17, 18, 19]
keys["boxes per spoke 2,1,4,3,6"] = [2, 1, 4, 3, 6]


def all_shifts(nums, key, sign):
    """Quadgram score of all 26 extra shifts at once (vectorised)."""
    nums = np.asarray(nums)
    kk = np.asarray([key[i % len(key)] for i in range(len(nums))])
    base = (nums - 1 + 7 + sign * kk) % 26
    m = (base[None, :] + np.arange(26)[:, None]) % 26
    idx = ((m[:, :-3] * 26 + m[:, 1:-2]) * 26 + m[:, 2:-1]) * 26 + m[:, 3:]
    return LPF[idx].mean(axis=1)


def text_of(nums, key, sign, shift):
    return "".join(A[(n - 1 + 7 + shift + sign * key[i % len(key)]) % 26] for i, n in enumerate(nums))


trials = []
for kname, key in keys.items():
    for sign in ([+1] if kname.startswith("no key") else [+1, -1]):
        trials.append((kname, key, sign))

results = []
for oname, cells in orders.items():
    nums = [g[r][c] for r, c in cells]
    for kname, key, sign in trials:
        sc = all_shifts(nums, key, sign)
        for shift in range(26):
            results.append((float(sc[shift]), oname, kname, sign, shift, nums))
results.sort(key=lambda x: -x[0])
NTRIALS = len(results)

# ---- baselines ----
poem = "".join(num2let(g[r][c]) for r, c in lower_diagonals())[:161]
base_poem = score(poem)
random.seed(7)
upnums = [g[r][c] for r, c in orders["rows L-R"]]
NNULL = 300
null = []
for t in range(NNULL):
    best = -99.0
    for o in range(len(orders)):  # one shuffle per reading order -> same search size
        sh = upnums[:]
        random.shuffle(sh)
        for kname, key, sign in trials:
            best = max(best, float(all_shifts(sh, key, sign).max()))
    null.append(best)
null.sort()

out = []
out.append("Scorer: mean log-probability per letter quadgram (English Bible text). Higher = more English-like.")
out.append("Poem triangle (real English, 161 letters): %.3f" % base_poem)
out.append("Upper triangle: %d reading orders x %d key/sign choices x 26 shifts = %d decryptions tried"
           % (len(orders), len(trials), NTRIALS))
out.append("Null: %d runs; each run shuffles the same 118 numbers once per reading order and keeps" % NNULL)
out.append("  the best score over the same %d trials." % NTRIALS)
out.append("  null best: median %.3f, 95th pct %.3f, max %.3f"
           % (null[NNULL // 2], null[int(NNULL * 0.95)], null[-1]))
out.append("  real best: %.3f -> null runs scoring at least as high: %d of %d"
           % (results[0][0], sum(1 for x in null if x >= results[0][0]), NNULL))
out.append("")
out.append("Top 15 real trials (score, order, key, sign, extra shift):")
for sc, o, k, sg, sh, nums in results[:15]:
    out.append("  %.3f  %-42s %-55s %+d  %2d" % (sc, o, k, sg, sh))
sc, o, k, sg, sh, nums = results[0]
out.append("")
out.append("Best candidate, for inspection only (first 40 letters): " + text_of(nums, keys[k], sg, sh)[:40])
open(os.path.join(RES, "upper_attacks.txt"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
