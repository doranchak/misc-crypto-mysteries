#!/usr/bin/env python3
"""Resolve the O = 1/6 ambiguity word by word with a dictionary.

For every word (run of Y-groups between R-groups) enumerate all readings,
keep those with a sane case pattern (Capitalised or all lowercase) whose
lowercase form is in the Norvig 50k word list, and rank by frequency.
Prints counts and the chosen word only (no raw candidate dumps).
"""
import itertools, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decode import LINES, CLUES, groups, readings

HERE = os.path.dirname(os.path.abspath(__file__))
freq = {}
for line in open(os.path.join(HERE, "count_1w_top50k.txt")):
    w, c = line.split()
    freq[w] = int(c)


def case_ok(w):
    return w.islower() or (w[0].isupper() and (len(w) == 1 or w[1:].islower()))


def best(tokens):
    opts = [readings(t) for t in tokens]
    cands = []
    for combo in itertools.product(*opts):
        w = "".join(combo)
        if case_ok(w) and w.lower() in freq:
            cands.append((freq[w.lower()], w))
    if not cands:
        # no single word fits: allow ONE missing space (two dictionary words)
        for combo in itertools.product(*opts):
            w = "".join(combo)
            for k in range(1, len(w)):
                a, b = w[:k], w[k:]
                if case_ok(a) and b.islower() and a.lower() in freq and b in freq:
                    cands.append((min(freq[a.lower()], freq[b]), w))
    cands.sort(reverse=True)
    n_all = 1
    for o in opts:
        n_all *= len(o)
    return n_all, cands


def solve(ct):
    g = groups(ct)
    out, word, report = [], [], []
    for t in g + ["RRR"]:
        if t[0] == "Y":
            word.append(t)
            continue
        if word:
            n_all, c = best(word)
            w = c[0][1] if c else "?" * len(word)
            report.append({"groups": word, "readings": n_all,
                           "dictionary_hits": len(c), "chosen": w,
                           "runner_up": c[1][1] if len(c) > 1 else None})
            out.append(w)
            word = []
        out.append(readings(t)[0])
    return "".join(out[:-1]), report


if __name__ == "__main__":
    pt, rep = solve("".join(LINES))
    for r in rep:
        print(len(r["groups"]), r["readings"], r["dictionary_hits"])
    print("plaintext length", len(pt))
    for k, v in CLUES.items():
        print(k, "->", solve(v)[0])
    res = {"plaintext": pt, "words": rep}
    if len(sys.argv) > 1:
        json.dump(res, open(sys.argv[1], "w"), indent=1)
        open(os.path.splitext(sys.argv[1])[0] + ".txt", "w").write(pt + "\n")
