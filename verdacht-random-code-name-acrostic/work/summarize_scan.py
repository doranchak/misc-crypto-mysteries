"""Summarize run_phrase_scan.sh outputs into ../results/phrase_scan_summary.txt (counts only, no corpus text).

usage: python3 summarize_scan.py <scan_outdir> [<scan_outdir> ...]
"""
import os
import re
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "results", "phrase_scan_summary.txt")

LABEL = {"pg": "Project Gutenberg (HF manu/project_gutenberg, en)", "bookcorpus": "BookCorpusOpen",
         "ao3": "AO3 fan-fiction sample", "misc": "creepypasta collection"}


def main():
    agg = defaultdict(lambda: [0, 0, 0, 0, 0])
    extra = []
    for d in sys.argv[1:]:
        for line in open(os.path.join(d, "counts.txt")):
            line = line.rstrip("\n")
            if line.startswith("subs:"):
                nums = [int(x) for x in re.findall(r": (\d+)", line)]
                extra.append(f"OpenSubtitles 2018 English (441M lines): {nums[0]} lines contain 'people disappear'")
                extra.append(f"    or 'father said that day'; {nums[1]} of them match pattern A/B")
            elif "\tdocs=" in line:
                f, docs, a, b, c = line.split("\t")
                k = f.split("/")[0]
                v = agg[k]
                v[0] += 1
                v[1] += int(docs.split("=")[1])
                v[2] += int(a.split("=")[1])
                v[3] += int(b.split("=")[1])
                v[4] += int(c.split("=")[1])
    lines = [f"{'corpus':52s} {'files':>5s} {'docs':>8s} {'A':>3s} {'B':>3s} {'C':>4s}"]
    for k in ["pg", "bookcorpus", "ao3", "misc"]:
        if k in agg:
            v = agg[k]
            lines.append(f"{LABEL[k]:52s} {v[0]:5d} {v[1]:8d} {v[2]:3d} {v[3]:3d} {v[4]:4d}")
    lines += extra
    lines.append("")
    lines.append("A = 'people disappear' + father/dad within 60 chars; B = 'my father said that day' with 'disappear'")
    lines.append("    in the 400 chars before; C = occurrences of 'people disappear,' (count only)")
    lines.append("Planted control (the decoded sentence in a dummy parquet + gz file): found by A, B, C and the subs grep.")
    open(OUT, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
