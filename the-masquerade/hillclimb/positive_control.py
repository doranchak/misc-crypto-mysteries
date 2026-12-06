#!/usr/bin/env python3
"""
Positive control: how detectable would a genuine monoalphabetic English plaintext of this length be?
Takes 49-letter windows of English prose that is NOT in the language model's training text
(the repo's own notes), enciphers each with a random substitution, then runs the same
hill-climb + shuffled-control procedure as run_experiments.py.
Writes positive_control.json.
"""
import json, os, random, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(7)
src = ""
for p in ("../../tbstewa-custom-cipher/NOTES.md", "../../zendian-problem/NOTES.md"):
    fp = os.path.join(HERE, p)
    if os.path.exists(fp):
        src += " " + open(fp).read()
letters = re.sub(r"[^a-z]", "", src.lower())
print("source letters", len(letters))


def run(seq, restarts, shuffle=0):
    args = [os.path.join(HERE, "hc"), ",".join(map(str, seq)), str(restarts)]
    if shuffle:
        args.append(str(shuffle))
    out = subprocess.run(args, capture_output=True, text=True, cwd=HERE).stdout.split()
    return float(out[0]), out[1]


rows = []
for t in range(12):
    start = random.randrange(0, len(letters) - 49)
    plain = letters[start:start + 49]
    perm = list(range(26)); random.shuffle(perm)
    seq = [perm[ord(c) - 97] for c in plain]
    # relabel to 0..K-1 by first appearance (like our class ids)
    m = {}
    seq = [m.setdefault(x, len(m)) for x in seq]
    real, text = run(seq, 3000)
    ctrl = [run(seq, 3000, s)[0] for s in range(1, 21)]
    mean = sum(ctrl) / len(ctrl)
    sd = (sum((x - mean) ** 2 for x in ctrl) / (len(ctrl) - 1)) ** 0.5
    rows.append({"plain": plain, "symbols": len(set(seq)), "real": real, "found": text,
                 "ctrl_mean": mean, "ctrl_sd": sd, "z": (real - mean) / sd,
                 "letters_correct": sum(a == b.lower() for a, b in zip(plain, text))})
    print(rows[-1]["symbols"], round(real, 1), round(mean, 1), round(rows[-1]["z"], 1), rows[-1]["letters_correct"], text[:30])
json.dump(rows, open(os.path.join(HERE, "positive_control.json"), "w"), indent=1)
