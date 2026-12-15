"""Build the word list used by the word-segmentation score: Spanish word counts from Gutenberg-es + Spanish
Wikipedia (one shard), merged; plus a small list of 1936 names/places (work/extra_words.txt) given a fixed count.
Output: lines 'WORD log10prob'. Usage: python3.11 -I make_dict.py OUT gutenberg_counts wiki_counts [mincount]"""
import math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
out, files = sys.argv[1], sys.argv[2:4]
minc = int(sys.argv[4]) if len(sys.argv) > 4 else 5
cnt = {}
for fn in files:
    tot = 0; d = {}
    for line in open(fn):
        p = line.split()
        if len(p) != 2: continue
        c, w = int(p[0]), p[1]
        d[w] = c; tot += c
    for w, c in d.items():   # average relative frequencies of the two corpora
        cnt[w] = cnt.get(w, 0) + c / tot / len(files)
extra = [w.strip().upper() for w in (HERE / "extra_words.txt").read_text().split() if w.strip()]
for w in extra:
    cnt[w] = max(cnt.get(w, 0), 2e-6)
# drop very rare forms (noise), keep single letters only if real Spanish words
keep = {w: p for w, p in cnt.items() if p >= minc * 1e-8 or w in extra}
for w in list(keep):
    if len(w) == 1 and w not in ("A", "Y", "O", "E", "U"): del keep[w]
tot = sum(keep.values())
with open(out, "w") as f:
    for w, p in sorted(keep.items(), key=lambda x: -x[1]):
        f.write("%s %.4f\n" % (w, math.log10(p / tot)))
print(len(keep), "words")
