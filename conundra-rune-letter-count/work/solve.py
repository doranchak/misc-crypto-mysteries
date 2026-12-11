"""Conundra (r/cryptograms g2t1wx): rune string -> letters -> frequency ranking -> link.

Run:  /opt/homebrew/bin/python3.11 -I work/solve.py   (from the folder conundra-rune-letter-count)
Writes results/solve_output.txt and results/results.json.
"""
import collections
import json
import os
import re
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
post = json.load(open(os.path.join(ROOT, "source", "reddit_post_arctic_shift.json")))["data"][0]
text = post["selftext"]
lines = text.split("\n")
runes = next(l for l in lines if re.search("[ᚠ-᛿]", l)).strip()
latin = next(l for l in lines if l.startswith("Itob")).strip()

out = []
p = out.append
p(f"rune string length {len(runes)}, OP's Latin transliteration length {len(latin)}")

# 1. rune -> letter key, checked against OP's own transliteration
key = collections.defaultdict(set)
for r, l in zip(runes, latin.lower()):
    key[r].add(l)
assert all(len(v) == 1 for v in key.values()), "inconsistent transliteration"
key = {r: next(iter(v)) for r, v in key.items()}
p("\nrune key (16 runes, one letter each; agrees with OP's transliteration at all 544 positions):")
for r, l in sorted(key.items(), key=lambda kv: kv[1]):
    p(f"  {r}  U+{ord(r):04X}  {unicodedata.name(r):35s} -> {l}")
decoded = "".join(key[r] for r in runes)
assert decoded == latin.lower()

# 2. letter counts
cnt = collections.Counter(decoded)
ranked = sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))
p("\nletter counts, most to least frequent:")
for l, n in ranked:
    p(f"  {l}  {n:3d}  = 4 x {n // 4}")
counts = sorted(cnt.values())
assert counts == [4 * k for k in range(1, 17)], counts
answer = "".join(l for l, _ in ranked)
p(f"\ncounts are exactly 4,8,12,...,64 (sum 4*136 = {sum(counts)}), all distinct -> ranking is unambiguous")
p(f"letters in descending order: {answer}")
p("split: bit.ly / secondquark  ->  https://bit.ly/secondquark")
p("bit.ly/secondquark -> 301 -> https://www.con-undra.com/  (bitlink created 2020-04-02 00:10 UTC; checked 2026-12-11)")

# 3. the order of the letters carries nothing else: shuffled bag
seen = []
for ch in decoded:
    if ch not in seen:
        seen.append(ch)
p(f"\nfirst-appearance order: {''.join(seen)}  (not meaningful)")
for q in range(4):
    c = collections.Counter(decoded[q * 136:(q + 1) * 136])
    p(f"  quarter {q + 1}: counts in rank order {[c[x] for x in answer]}")
N = len(decoded)
ic = sum(v * (v - 1) for v in cnt.values()) / (N * (N - 1))
p(f"IC {ic:.4f} (comes only from the skewed bag; quarters are not 1:2:...:16 copies -> letters were simply shuffled)")

open(os.path.join(ROOT, "results", "solve_output.txt"), "w").write("\n".join(out) + "\n")
json.dump({
    "runes": runes,
    "latin": decoded,
    "key": {r: key[r] for r in sorted(key, key=lambda r: key[r])},
    "counts": dict(ranked),
    "answer": answer,
    "link": "https://bit.ly/secondquark",
    "target": "https://www.con-undra.com/",
}, open(os.path.join(ROOT, "results", "results.json"), "w"), ensure_ascii=False, indent=1)
print("\n".join(out))
