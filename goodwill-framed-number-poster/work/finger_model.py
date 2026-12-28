"""Where does the keypad excess come from? Row / column / roll structure, and the keypad-drawing check.

Numpad (7 8 9 / 4 5 6 / 1 2 3 / 0), right hand: index on the 1-4-7 column, middle on 2-5-8, ring on 3-6-9.
  same row     = two different keys in one keypad row (finger roll, hand stays put)
  same column  = same finger moves up or down
  inward roll  = towards the index finger (6->5->4, 3->2->1, 9->8->7)
Null = 20,000 shuffles of the body digits within the line structure.
Also: split the digits at pen lifts (steps to a non-neighbour key) to test "letters drawn on a keypad"
(r/ciphers 1yhjfzd style, where 131 of 134 steps went to neighbours and each group was 3-7 keys long).
Writes results/finger_model.json
"""
import sys, os, json, random, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import BODY, BODY_LINES, NUMPAD, step_kind

random.seed(11)
ROW = {d: NUMPAD[d][0] for d in "123456789"}
COL = {d: NUMPAD[d][1] for d in "123456789"}


def classes(lines):
    c = collections.Counter()
    for ln in lines:
        for a, b in zip(ln, ln[1:]):
            if a == b:
                c["repeat"] += 1
            elif "0" in (a, b):
                c["zero"] += 1
            elif ROW[a] == ROW[b]:
                c["same row"] += 1
                c["same row, inward (towards index)" if COL[b] < COL[a] else "same row, outward"] += 1
                if abs(COL[a] - COL[b]) == 2:
                    c["same row, skip (e.g. 4-6)"] += 1
            elif COL[a] == COL[b]:
                c["same column"] += 1
                c["same column, 1 row" if abs(ROW[a] - ROW[b]) == 1 else "same column, 2 rows"] += 1
            else:
                c["row and column change"] += 1
        for i in range(len(ln) - 2):
            t = ln[i:i + 3]
            if "0" not in t and ROW[t[0]] == ROW[t[1]] == ROW[t[2]] and len(set(t)) == 3:
                c["3-key row sweep"] += 1
                c["3-key sweep inward (654,321,987)" if COL[t[0]] > COL[t[1]] > COL[t[2]] else
                  "3-key sweep outward (456,123,789)" if COL[t[0]] < COL[t[1]] < COL[t[2]] else "3-key row other"] += 1
    return c


def shuffle_lines(lines):
    allc = list("".join(lines)); random.shuffle(allc)
    out, i = [], 0
    for ln in lines:
        out.append("".join(allc[i:i + len(ln)])); i += len(ln)
    return out


obs = classes(BODY_LINES)
N = 20000
sims = collections.defaultdict(list)
for _ in range(N):
    c = classes(shuffle_lines(BODY_LINES))
    for k in obs:
        sims[k].append(c.get(k, 0))
res = {"classes": {}}
for k in sorted(obs, key=lambda x: -obs[x]):
    arr = sims[k]; m = sum(arr) / N; sd = (sum((x - m) ** 2 for x in arr) / N) ** 0.5
    res["classes"][k] = {"obs": obs[k], "shuffle_mean": round(m, 1), "ratio": round(obs[k] / m, 2) if m else None,
                         "z": round((obs[k] - m) / sd, 1) if sd else None,
                         "p_ge": sum(x >= obs[k] for x in arr) / N, "p_le": sum(x <= obs[k] for x in arr) / N}

# dwell: how long the typist stays inside one keypad row (maximal same-row stretches, repeats included)
def dwell(lines):
    out = []
    for ln in lines:
        cur = 1
        for a, b in zip(ln, ln[1:]):
            if "0" not in (a, b) and ROW[a] == ROW[b]:
                cur += 1
            else:
                out.append(cur); cur = 1
        out.append(cur)
    return out


d = dwell(BODY_LINES)
dn = [sum(dwell(shuffle_lines(BODY_LINES))) / len(dwell(shuffle_lines(BODY_LINES))) for _ in range(2000)]
res["row_dwell"] = {"mean": round(sum(d) / len(d), 2), "max": max(d), "hist": dict(sorted(collections.Counter(d).items())),
                    "shuffle_mean_of_means": round(sum(dn) / len(dn), 2)}

# keypad drawing: groups split at pen lifts (non-neighbour steps); repeats draw nothing
groups = []
for ln in BODY_LINES:
    cur = ln[0]
    for a, b in zip(ln, ln[1:]):
        if step_kind(a, b) == "far":
            groups.append(cur); cur = b
        else:
            cur += b
    groups.append(cur)
lens = [len(g) for g in groups]
res["pen_lift_groups"] = {"count": len(groups), "lengths": lens,
                          "share_of_digits_in_groups_longer_than_10": round(sum(l for l in lens if l > 10) / sum(lens), 3),
                          "far_steps": sum(1 for ln in BODY_LINES for a, b in zip(ln, ln[1:]) if step_kind(a, b) == "far"),
                          "steps": sum(len(ln) - 1 for ln in BODY_LINES)}
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "finger_model.json"), "w"), indent=1)
for k, v in res["classes"].items():
    print(f"{k:38s} {v}")
print("dwell", res["row_dwell"])
print("pen-lift groups", res["pen_lift_groups"]["count"], sorted(lens, reverse=True)[:12], res["pen_lift_groups"]["share_of_digits_in_groups_longer_than_10"])
