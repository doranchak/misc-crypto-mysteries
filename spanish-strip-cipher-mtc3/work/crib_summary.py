"""Summarize crib scans: TSV lines 'word, consistent positions, best pos, best F, 2nd F' -> table rows with the
gap between best and 2nd-best placement. A right crib on control c0 stood out (MINISTRO: gap 0.06, F -0.52).
Usage: python3.11 -I crib_summary.py IN.tsv OUT.txt"""
import sys
rows = []
for line in open(sys.argv[1]):
    p = line.rstrip("\n").split("\t")
    if len(p) < 5 or not p[3]: continue
    w, nc, pos, b, s = p[0], p[1], p[2], float(p[3]), float(p[4]) if p[4] else float("nan")
    rows.append((b, w, nc, pos, s))
rows.sort(reverse=True)
with open(sys.argv[2], "w") as f:
    for b, w, nc, pos, s in rows:
        gap = b - s
        note = "stands out" if gap >= 0.05 and b >= -0.55 else "no standout placement"
        f.write("%s\t%s\t%s\t%.4f\t%.4f\t%s (gap %.3f)\n" % (w, nc, pos, b, s, note, gap))
print(len(rows), "cribs")
