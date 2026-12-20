"""Two-thumb 'number-row mash' fingerprint of the 31-digit comment.

Phone keyboards (iOS/Android "123" layer) put 1 2 3 4 5 6 7 8 9 0 in one row.
Typing with two thumbs: left thumb covers 1-5, right thumb 6-0.
Tests (all conditioned on the observed digit counts via shuffles, so uneven
digit frequencies cannot fake a pattern):
  - hand alternation rate
  - distance between consecutive keys typed by the same thumb
  - ABAB 'trills' (s[i] == s[i+2] != s[i+1])
  - absence of the two middle keys 5 and 6
Writes results/mash_stats.txt and results/mash_stats.json.
Run: /opt/homebrew/bin/python3.11 -I work/mash_stats.py <report_dir>
"""
import sys, os, json, random, math

R = sys.argv[1]
S = "3010283477292919182827789190318"
ROW = "1234567890"
POS = {d: i for i, d in enumerate(ROW)}
HAND = {d: ("L" if POS[d] < 5 else "R") for d in ROW}


def feats(s):
    alt = sum(HAND[a] != HAND[b] for a, b in zip(s, s[1:]))
    same = [abs(POS[a] - POS[b]) for a, b in zip(s, s[1:]) if HAND[a] == HAND[b]]
    trills = sum(s[i] == s[i + 2] != s[i + 1] for i in range(len(s) - 2))
    return {"alternations": alt, "transitions": len(s) - 1,
            "same_thumb_moves": len(same),
            "same_thumb_mean_dist": (sum(same) / len(same)) if same else 0.0,
            "trills": trills}


obs = feats(S)
rng = random.Random(1)
N = 200_000
ge_alt = ge_tr = le_dist = 0
alts = []
digits = list(S)
for _ in range(N):
    rng.shuffle(digits)
    f = feats(digits)
    alts.append(f["alternations"])
    ge_alt += f["alternations"] >= obs["alternations"]
    ge_tr += f["trills"] >= obs["trills"]
    le_dist += f["same_thumb_mean_dist"] <= obs["same_thumb_mean_dist"]
mean_alt = sum(alts) / N
sd_alt = math.sqrt(sum((a - mean_alt) ** 2 for a in alts) / N)

# absence of 5 and 6 under uniformly random digits
p56 = 0.8 ** 31
p_adjacent_pair = 1 - (1 - p56) ** 9  # some adjacent pair of number-row keys absent (approx.)
p_any_two = sum((-1) ** k * math.comb(10, k) * math.comb(k, 2) * ((10 - k) / 10) ** 31 for k in range(2, 11))

# a minimal two-thumb mash model: alternate thumbs with prob a, each thumb stays within 0-2 keys of its last key,
# thumbs avoid the middle two keys with prob m. How often does it produce the observed features?
def mash(n, a=0.77, m=0.97, rng=random):
    zone = {"L": [0, 1, 2, 3, 4], "R": [5, 6, 7, 8, 9]}
    last = {"L": rng.choice([0, 1, 2]), "R": rng.choice([7, 8, 9])}
    h = rng.choice("LR")
    out = []
    for _ in range(n):
        if out and rng.random() < a:
            h = "R" if h == "L" else "L"
        while True:
            k = min(max(last[h] + rng.choice([-2, -1, -1, 0, 1, 1, 2]), zone[h][0]), zone[h][-1])
            if k in (4, 5) and rng.random() < m:
                continue
            break
        last[h] = k
        out.append(ROW[k])
    return "".join(out)


sim = [mash(31, rng=rng) for _ in range(20000)]
sim_no56 = sum(("5" not in x and "6" not in x) for x in sim) / len(sim)
sim_alt = sum(feats(x)["alternations"] for x in sim) / len(sim)
sim_tr = sum(feats(x)["trills"] for x in sim) / len(sim)
examples = sim[:6]

res = {
    "string": S,
    "hands": "".join(HAND[d] for d in S),
    "observed": obs,
    "shuffle_N": N,
    "alternation_shuffle_mean": round(mean_alt, 2), "alternation_shuffle_sd": round(sd_alt, 2),
    "alternation_z": round((obs["alternations"] - mean_alt) / sd_alt, 2),
    "p_alternation_ge_obs": ge_alt / N,
    "p_trills_ge_obs": ge_tr / N,
    "p_same_thumb_dist_le_obs": le_dist / N,
    "p_no_5_no_6_uniform": p56,
    "p_some_adjacent_pair_absent_uniform": p_adjacent_pair,
    "p_any_two_digits_absent_uniform": p_any_two,
    "mash_model": {"alt_prob": 0.77, "middle_avoid": 0.97,
                   "share_without_5_and_6": round(sim_no56, 3), "mean_alternations": round(sim_alt, 2),
                   "mean_trills": round(sim_tr, 2), "examples": examples},
}
with open(os.path.join(R, "results", "mash_stats.json"), "w") as f:
    json.dump(res, f, indent=1)
with open(os.path.join(R, "results", "mash_stats.txt"), "w") as f:
    for k, v in res.items():
        line = "%s: %s" % (k, v)
        print(line)
        f.write(line + "\n")
