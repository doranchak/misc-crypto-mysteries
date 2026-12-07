"""Aggregate abbrscan hits -> ../results/corpus_phrases.json (browser rows) and
../results/corpus_calibration.json (McCormick vs null targets).

Features kept per (rule, target stretch, phrase):
  m  matched McCormick letters      d  edits (substitution / insertion / deletion)
  p  letters in the phrase          r  letters the rule removed (p - reduced length)
  w  words in the phrase            f  times the phrase was found in the corpus
Default score = m - 3d - 0.1r (the browser lets you change the weights).

Calibration.  The same scan ran against five null target sets with McCormick's
segment lengths:
  letter nulls: markovA, markovB (order-2 Markov chains of his letters), shuffle
  unit nulls:   unitA, unitB (his own E-terminated units in random order)
Counts are of DISTINCT matched letter strings (so his repeated NCBE / WLD / PRSE
cannot inflate them).  For a match with base score s = m - 3d:
  lineA/B/C: his units shuffled within each segment (line make-up kept)
  chance  = mean number of distinct within-line-null strings reaching base >= s
  chanceL = the same for the letter nulls

usage: python3 -I aggregate.py HITS_DIR
"""
import bisect, collections, glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
HITS = sys.argv[1]
SNAME = ["skel", "skel_noH", "skel_noHY", "init_vowel", "skel_E", "skel_noH_E",
         "finalE", "finalE_noH", "trunc3", "collapse_noH", "initials"]
SDESC = {
    "skel": "drop A E I O U",
    "skel_noH": "drop A E I O U and H",
    "skel_noHY": "drop A E I O U, H and Y",
    "init_vowel": "drop vowels except a word-initial A/I/O/U",
    "skel_E": "drop A E I O U, end each word with E (E = spacer)",
    "skel_noH_E": "drop A E I O U and H, end each word with E",
    "finalE": "drop A I O U and every E except a word-final E",
    "finalE_noH": "as finalE, and drop H",
    "trunc3": "first 3 consonants of each word",
    "collapse_noH": "drop A E I O U and H, write double letters once",
    "initials": "first letter of each word (acrostic)",
}
SVAR = ["N", "N", "N", "N", "W", "W", "W", "W", "N", "N", "W"]
LNULL, UNULL, WNULL = ["markovA", "markovB", "shuffle"], ["unitA", "unitB"], ["lineA", "lineB", "lineC"]
SETS = ["real"] + LNULL + UNULL + WNULL

targets = {}
for line in open(os.path.join(HERE, "targets.tsv")):
    tid, st, var, seg, s = line.rstrip("\n").split("\t")
    targets[int(tid)] = (st, var, int(seg), s)
tmap = json.load(open(os.path.join(HERE, "targets_map.json")))

rows = {}
words_total = sents_total = 0
src_words = collections.Counter()
for fn in glob.glob(os.path.join(HITS, "*.tsv")):
    for line in open(fn, errors="replace"):
        f = line.rstrip("\n").split("\t")
        if f[0] == "#STAT":
            words_total += int(f[2]); sents_total += int(f[4])
            src_words[os.path.basename(fn)[:-4].split("_")[0]] += int(f[2])
            continue
        if len(f) < 11:
            continue
        s, tid, toff, tlen, ed, nw, pl, rl = map(int, f[:8])
        src, doc, phrase = f[8], f[9], f[10]
        key = (s, tid, toff, tlen, phrase)
        r = rows.get(key)
        if r is None:
            rows[key] = r = {"s": s, "tid": tid, "toff": toff, "m": tlen, "d": ed, "w": nw, "p": pl, "r": pl - rl,
                             "f": 0, "src": collections.Counter(), "doc": doc, "phrase": phrase}
        r["f"] += 1; r["src"][src] += 1
print("distinct rows", len(rows), "words scanned", words_total)

def tstring(r):
    return targets[r["tid"]][3][r["toff"]:r["toff"] + r["m"]]

# best base score per distinct matched string, per (rule, set)
best = collections.defaultdict(dict)
cover = collections.defaultdict(dict)   # (rule,set) -> {(tid,toff,m): base}
for r in rows.values():
    st = targets[r["tid"]][0]
    b = r["m"] - 3 * r["d"]
    d = best[(r["s"], st)]; k = tstring(r)
    if b > d.get(k, -99):
        d[k] = b
    c = cover[(r["s"], st)]; k2 = (r["tid"], r["toff"], r["m"])
    if b > c.get(k2, -99):
        c[k2] = b
SORTED = {k: sorted(v.values()) for k, v in best.items()}

def n_ge(s, st, t):
    L = SORTED.get((s, st), [])
    return len(L) - bisect.bisect_left(L, t)

def covered(s, st, t):
    cov = set()
    for (tid, toff, m), b in cover[(s, st)].items():
        if b >= t:
            cov.update((tid, i) for i in range(toff, toff + m))
    return len(cov)

def stats(s, st):
    L = SORTED.get((s, st), [])
    return {"max": L[-1] if L else None, "u9": n_ge(s, st, 9), "u10": n_ge(s, st, 10), "u11": n_ge(s, st, 11),
            "u13": n_ge(s, st, 13), "cov9": covered(s, st, 9)}

def mean(dicts):
    return {k: round(sum((x[k] or 0) for x in dicts) / len(dicts), 1) for k in dicts[0]}

real_letters = {v: sum(len(t[3]) for t in targets.values() if t[0] == "real" and t[1] == v) for v in "WN"}
calib = []
for s, name in enumerate(SNAME):
    row = {"strategy": name, "desc": SDESC[name], "target": SVAR[s], "target_letters": real_letters[SVAR[s]]}
    for st in SETS:
        row[st] = stats(s, st)
    row["letter_null"] = mean([row[x] for x in LNULL])
    row["unit_null"] = mean([row[x] for x in UNULL])
    row["line_null"] = mean([row[x] for x in WNULL])
    row["null_max"] = {k: max((row[x][k] or 0) for x in SETS[1:]) for k in ("u9", "cov9")}
    row["rank_u9"] = 1 + sum((row[x]["u9"] or 0) >= (row["real"]["u9"] or 0) for x in SETS[1:])
    row["rank_cov9"] = 1 + sum((row[x]["cov9"] or 0) >= (row["real"]["cov9"] or 0) for x in SETS[1:])
    calib.append(row)

def chance(s, base, group):
    return round(sum(n_ge(s, st, base) for st in group) / len(group), 2)

# ---- browser rows ----
def region_text(tid, toff, m):
    s = targets[tid][3]
    return s[:toff], s[toff:toff + m], s[toff + m:]

def where(tid, toff, m):
    st, var, seg, s = targets[tid]
    if st != "real":
        return None
    tm = tmap[seg]
    if var == "N":
        idx = [i for i, ch in enumerate(tm["W"]) if ch != "E"]
        w0, w1 = idx[toff], idx[toff + m - 1]
    else:
        w0, w1 = toff, toff + m - 1
    return {"page": tm["page"], "line": tm["line"], "c0": tm["pos"][w0], "c1": tm["pos"][w1]}

def dscore(r):
    return r["m"] - 3 * r["d"] - 0.1 * r["r"]

by_region = collections.defaultdict(list)
for r in rows.values():
    by_region[(r["s"], r["tid"], r["toff"], r["m"], r["d"])].append(r)
keep = []
for lst in by_region.values():
    lst.sort(key=lambda r: (-r["f"], -dscore(r)))
    keep.extend(lst[:6])                       # at most 6 phrases per matched stretch and edit count
keep.sort(key=dscore, reverse=True)
quota = collections.Counter(); sel = []
for r in keep:
    st = targets[r["tid"]][0]
    grp = 0 if st == "real" else (1 if st in LNULL else (2 if st in UNULL else 3))
    lim = 700 if grp == 0 else 100
    if quota[(grp, r["s"])] < lim:
        quota[(grp, r["s"])] += 1; sel.append((grp, r))

browse = []
for grp, r in sel:
    pre, mid, post = region_text(r["tid"], r["toff"], r["m"])
    wh = where(r["tid"], r["toff"], r["m"])
    base = r["m"] - 3 * r["d"]
    browse.append([r["s"], grp, (wh["page"] * 100 + wh["line"]) if wh else 0,
                   pre[-12:], mid, post[:12], r["m"], r["d"], r["p"], r["r"], r["w"], r["f"],
                   chance(r["s"], base, WNULL), chance(r["s"], base, LNULL), r["phrase"],
                   ", ".join(f"{k} {v}" if v > 1 else k for k, v in r["src"].most_common(3)),
                   r["doc"] if r["f"] == 1 else "", [wh["c0"], wh["c1"]] if wh else None])

os.makedirs(os.path.join(HERE, "..", "results"), exist_ok=True)
json.dump({"fields": ["s", "null", "line", "pre", "match", "post", "m", "d", "p", "r", "w", "f", "chance", "chanceL",
                      "phrase", "sources", "doc", "span"],
           "strategies": [[n, SDESC[n], SVAR[i]] for i, n in enumerate(SNAME)],
           "rows": browse},
          open(os.path.join(HERE, "..", "results", "corpus_phrases.json"), "w"), separators=(",", ":"))
json.dump({"words_scanned": words_total, "sentences": sents_total, "words_by_source": src_words,
           "distinct_rows": len(rows), "calibration": calib},
          open(os.path.join(HERE, "..", "results", "corpus_calibration.json"), "w"), indent=1)
for c in calib:
    r, L, U, W = c["real"], c["letter_null"], c["unit_null"], c["line_null"]
    print(f'{c["strategy"]:13s} max {r["max"]}/{L["max"]}/{U["max"]}/{W["max"]}  u9 {r["u9"]}/{L["u9"]}/{U["u9"]}/{W["u9"]}  '
          f'cov9 {r["cov9"]}/{L["cov9"]}/{U["cov9"]}/{W["cov9"]}  rank u9 {c["rank_u9"]}/9 cov9 {c["rank_cov9"]}/9  (real/letter/unit/line)')
print("browse rows", len(browse))
