"""Keypad / typing statistics for the Goodwill number poster.

Writes results/stats.json. Run: /opt/homebrew/bin/python3.11 -I work/stats.py <control_text.txt>
The control text (any English prose) is only used to build "English through a cipher" nulls.
"""
import sys, os, json, random, collections, math, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import ROWS, BODY, BODY_LINES, NUMPAD, PHONE, NUMROW, step_kind

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "stats.json")
random.seed(20201)
res = {}

# ---------- basic counts ----------
cnt = collections.Counter(BODY)
res["n_body"] = len(BODY)
res["line_lengths"] = [len(r) for r in ROWS]
res["first_column"] = "".join(r[0] for r in ROWS)
res["digit_counts"] = {d: cnt.get(d, 0) for d in "0123456789"}
res["numpad_rows"] = {"top 7-8-9": sum(cnt[d] for d in "789"),
                      "home 4-5-6": sum(cnt[d] for d in "456"),
                      "bottom 1-2-3": sum(cnt[d] for d in "123"),
                      "0": cnt["0"]}
res["numpad_cols"] = {"left 1-4-7": sum(cnt[d] for d in "147"),
                      "middle 2-5-8": sum(cnt[d] for d in "258"),
                      "right 3-6-9": sum(cnt[d] for d in "369")}
ic = sum(v * (v - 1) for v in cnt.values()) / (len(BODY) * (len(BODY) - 1))
res["ic_x10"] = round(ic * 10, 3)


def pairs_of(lines):
    for ln in lines:
        for a, b in zip(ln, ln[1:]):
            yield a, b


def kinds(seq_pairs, layout=NUMPAD):
    c = collections.Counter(step_kind(a, b, layout) for a, b in seq_pairs)
    return {k: c.get(k, 0) for k in ("same", "orth", "diag", "far")}


within = list(pairs_of(BODY_LINES))
concat = list(zip(BODY, BODY[1:]))
res["pairs_within_lines"] = len(within)
res["numpad_kinds_within"] = kinds(within)
res["numpad_kinds_concat"] = kinds(concat)
# codewarrior0's 210/302: orthogonal neighbours + same key, lines concatenated
k = res["numpad_kinds_concat"]
res["codewarrior0_check"] = {"orth": k["orth"], "orth+same": k["orth"] + k["same"],
                             "orth+diag": k["orth"] + k["diag"],
                             "orth+diag+same": k["orth"] + k["diag"] + k["same"], "of": len(concat)}


# ---------- shuffle null ----------
def kind_counts_of_lines(lines, layout=NUMPAD):
    return kinds(pairs_of(lines), layout)


def shuffle_lines(lines):
    allc = list("".join(lines))
    random.shuffle(allc)
    out, i = [], 0
    for ln in lines:
        out.append("".join(allc[i:i + len(ln)])); i += len(ln)
    return out


N = 20000
obs = res["numpad_kinds_within"]
sims = collections.defaultdict(list)
for _ in range(N):
    kc = kind_counts_of_lines(shuffle_lines(BODY_LINES))
    for kk, v in kc.items():
        sims[kk].append(v)
    sims["neigh"].append(kc["orth"] + kc["diag"])
    sims["neigh+same"].append(kc["orth"] + kc["diag"] + kc["same"])
obs2 = dict(obs, **{"neigh": obs["orth"] + obs["diag"], "neigh+same": obs["orth"] + obs["diag"] + obs["same"]})
shuf = {}
for kk, arr in sims.items():
    m = sum(arr) / N
    sd = (sum((x - m) ** 2 for x in arr) / N) ** 0.5
    ge = sum(x >= obs2[kk] for x in arr) / N
    le = sum(x <= obs2[kk] for x in arr) / N
    shuf[kk] = {"obs": obs2[kk], "mean": round(m, 1), "sd": round(sd, 2), "z": round((obs2[kk] - m) / sd, 1),
                "p_ge": ge, "p_le": le, "max_seen": max(arr)}
res["shuffle_null_numpad_within"] = shuf
res["shuffle_N"] = N

# ---------- numpad vs number row discriminators ----------
NUMROW_ONLY = {frozenset(p) for p in (("3", "4"), ("6", "7"))}           # adjacent on number row, not numpad
NUMPAD_VERT = {frozenset((a, b)) for a, b in (("1", "4"), ("4", "7"), ("2", "5"), ("5", "8"), ("3", "6"), ("6", "9"))}


def disc(lines):
    c1 = c2 = 0
    for a, b in pairs_of(lines):
        s = frozenset((a, b))
        c1 += s in NUMROW_ONLY
        c2 += s in NUMPAD_VERT
    return c1, c2


o1, o2 = disc(BODY_LINES)
s1, s2 = [], []
for _ in range(N):
    x, y = disc(shuffle_lines(BODY_LINES)); s1.append(x); s2.append(y)
res["layout_discriminators"] = {
    "numrow_only_steps(3-4,6-7)": {"obs": o1, "shuffle_mean": round(sum(s1) / N, 1), "p_le": sum(v <= o1 for v in s1) / N},
    "numpad_vertical_steps": {"obs": o2, "shuffle_mean": round(sum(s2) / N, 1), "p_ge": sum(v >= o2 for v in s2) / N},
}

# ---------- direction of travel on the numpad ----------
dirs = collections.Counter()
for a, b in within:
    if a == b or step_kind(a, b) == "far" or "0" in (a, b):
        continue
    (r1, c1), (r2, c2) = NUMPAD[a], NUMPAD[b]
    if r1 == r2:
        dirs["left" if c2 < c1 else "right"] += 1
    elif c1 == c2:
        dirs["up" if r2 < r1 else "down"] += 1
    else:
        dirs["diag_" + ("up" if r2 < r1 else "down") + "_" + ("left" if c2 < c1 else "right")] += 1
res["numpad_directions"] = dict(dirs)
# shuffle null for leftward share of horizontal moves
lw = []
for _ in range(5000):
    sl = shuffle_lines(BODY_LINES)
    L = R = 0
    for a, b in pairs_of(sl):
        if a != b and "0" not in (a, b) and NUMPAD[a][0] == NUMPAD[b][0] and abs(NUMPAD[a][1] - NUMPAD[b][1]) == 1:
            if NUMPAD[b][1] < NUMPAD[a][1]: L += 1
            else: R += 1
    lw.append(L / max(1, L + R))
obs_l = dirs["left"] / (dirs["left"] + dirs["right"])
res["leftward_share"] = {"obs": round(obs_l, 3), "shuffle_mean": round(sum(lw) / len(lw), 3),
                         "p_ge": sum(v >= obs_l for v in lw) / len(lw)}

# ---------- frequent n-grams ----------
def ngrams(n):
    c = collections.Counter()
    for ln in BODY_LINES:
        for i in range(len(ln) - n + 1):
            c[ln[i:i + n]] += 1
    return c


res["top_trigrams"] = ngrams(3).most_common(12)
res["top_bigrams"] = ngrams(2).most_common(15)
# bigram transition matrix (within lines)
tm = [[0] * 10 for _ in range(10)]
for a, b in within:
    tm[int(a)][int(b)] += 1
res["bigram_matrix"] = tm


# ---------- long repeats ----------
def repeats(s, minlen=6):
    found = {}
    n = len(s)
    for L in range(minlen, 20):
        seen = collections.defaultdict(list)
        for i in range(n - L + 1):
            seen[s[i:i + L]].append(i)
        for k2, v in seen.items():
            if len(v) > 1:
                found[k2] = v
    # keep maximal ones
    keys = sorted(found, key=len, reverse=True)
    maximal = []
    for k2 in keys:
        if not any(k2 in m for m in maximal):
            maximal.append(k2)
    return [(m, found[m]) for m in maximal]


res["repeats_ge6"] = repeats(BODY)


def longest_repeat(s):
    best = 0
    for L in range(3, 30):
        seen = set(); hit = False
        for i in range(len(s) - L + 1):
            t = s[i:i + L]
            if t in seen:
                hit = True; break
            seen.add(t)
        if hit:
            best = L
        else:
            break
    return best


obs_lr = longest_repeat(BODY)
# order-1 Markov null (fitted transitions, same length, same line structure ignored)
start = collections.Counter(BODY)
trans = collections.defaultdict(collections.Counter)
for a, b in concat:
    trans[a][b] += 1


def gen_markov(n):
    s = [random.choice(BODY)]
    while len(s) < n:
        t = trans[s[-1]]
        if not t:
            s.append(random.choice(BODY)); continue
        r = random.random() * sum(t.values())
        for d, w in t.items():
            r -= w
            if r <= 0:
                s.append(d); break
    return "".join(s)


mk = [longest_repeat(gen_markov(len(BODY))) for _ in range(3000)]
sh = []
for _ in range(3000):
    l = list(BODY); random.shuffle(l); sh.append(longest_repeat("".join(l)))
res["longest_repeat"] = {"obs": obs_lr,
                         "shuffle_mean": round(sum(sh) / len(sh), 2), "shuffle_p_ge": sum(v >= obs_lr for v in sh) / len(sh),
                         "markov1_mean": round(sum(mk) / len(mk), 2), "markov1_p_ge": sum(v >= obs_lr for v in mk) / len(mk),
                         "markov1_dist": dict(sorted(collections.Counter(mk).items()))}

# ---------- maximal keypad-neighbour runs ----------
def runs(lines):
    out = []
    for ln in lines:
        cur = 1
        for a, b in zip(ln, ln[1:]):
            if step_kind(a, b) in ("orth", "diag", "same"):
                cur += 1
            else:
                out.append(cur); cur = 1
        out.append(cur)
    return out


rr = runs(BODY_LINES)
res["neighbour_runs"] = {"count": len(rr), "max": max(rr), "mean": round(sum(rr) / len(rr), 2),
                         "hist": dict(sorted(collections.Counter(rr).items()))}
smax = [max(runs(shuffle_lines(BODY_LINES))) for _ in range(5000)]
res["neighbour_runs"]["shuffle_max_mean"] = round(sum(smax) / len(smax), 2)
res["neighbour_runs"]["shuffle_p_max_ge"] = sum(v >= max(rr) for v in smax) / len(smax)

# ---------- English-through-cipher nulls ----------
if len(sys.argv) > 1:
    txt = open(sys.argv[1], encoding="utf-8", errors="ignore").read()
    txt = re.sub(r"[^A-Z]", "", txt.upper())
    txt = txt[len(txt) // 10:]  # skip front matter
    import string
    ALPH = string.ascii_uppercase

    def enc_checkerboard(pt, rows, suffix=False):
        # random straddling checkerboard: 8 one-digit letters + 2 rows of 10 (20 slots for 18 letters + 2 punct)
        digits = list("0123456789")
        letters = list(ALPH); random.shuffle(letters)
        free = [d for d in digits if d not in rows]
        table = {}
        for d in free:
            table[letters.pop()] = d
        slots = [r + c for r in rows for c in digits]
        random.shuffle(slots)
        for L in letters:
            table[L] = slots.pop() if not suffix else slots.pop()[::-1]
        return "".join(table[c] for c in pt)

    def enc_a1z26(pt):
        return "".join(str(ALPH.index(c) + 1) for c in pt)

    def enc_mod_pairs(pt):  # random 2-digit homophonic, 3-4 codes per letter
        codes = [f"{i:02d}" for i in range(100)]; random.shuffle(codes)
        hom = collections.defaultdict(list)
        for i, cd in enumerate(codes[:26 * 3]):
            hom[ALPH[i % 26]].append(cd)
        return "".join(random.choice(hom[c]) for c in pt)

    def rate(s):
        s = s[:303]
        kc = kinds(zip(s, s[1:]))
        n = len(s) - 1
        return (kc["orth"] + kc["diag"] + kc["same"]) / n, kc["orth"] / n

    ctrl = {}
    for name, f in (("straddling checkerboard (prefix rows)", lambda p: enc_checkerboard(p, random.sample("0123456789", 2))),
                    ("straddling checkerboard (suffix rows)", lambda p: enc_checkerboard(p, random.sample("0123456789", 2), True)),
                    ("A1Z26 run together", enc_a1z26),
                    ("2-digit homophonic", enc_mod_pairs)):
        vals = []
        for _ in range(2000):
            st = random.randrange(0, len(txt) - 400)
            vals.append(rate(f(txt[st:st + 400])))
        a = [v[0] for v in vals]; b = [v[1] for v in vals]
        ctrl[name] = {"neigh+same_mean": round(sum(a) / len(a), 3), "neigh+same_max": round(max(a), 3),
                      "orth_mean": round(sum(b) / len(b), 3), "orth_max": round(max(b), 3)}
    ob = res["numpad_kinds_concat"]
    n = len(concat)
    ctrl["poster"] = {"neigh+same": round((ob["orth"] + ob["diag"] + ob["same"]) / n, 3), "orth": round(ob["orth"] / n, 3)}
    res["cipher_controls_numpad_rates"] = ctrl

os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(res, open(OUT, "w"), indent=1)
for k2 in ("digit_counts", "numpad_rows", "numpad_cols", "numpad_kinds_within", "codewarrior0_check",
           "shuffle_null_numpad_within", "layout_discriminators", "numpad_directions", "leftward_share",
           "top_trigrams", "repeats_ge6", "longest_repeat", "neighbour_runs", "cipher_controls_numpad_rates", "ic_x10"):
    print(k2, json.dumps(res.get(k2)))
