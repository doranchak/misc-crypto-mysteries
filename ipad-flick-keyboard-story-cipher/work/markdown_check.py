#!/usr/bin/env python3
"""Test: were the 14 missing G-symbols ("*") eaten by Markdown italics?

Encipher the author's published story (r/cosmichorror 1qbb4a2) with the
iPad flick key, render it as CommonMark (markdown-it-py), keep only the text
(dropping <em>/<strong> markers) and compare with the posted ciphertext.

Needs markdown-it-py:  /opt/homebrew/bin/python3.11 -I work/markdown_check.py
"""
import json, os, sys
from markdown_it import MarkdownIt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import solve  # noqa: E402

ROOT = os.path.dirname(HERE)
data = json.load(open(os.path.join(ROOT, "results", "data.json")))
posted = solve.fold_quotes(data["ct"])
true_ct = solve.encode(data["story"])

md = MarkdownIt("commonmark")


def visible_text(src):
    """Render src, return the text a reader would copy (emphasis markers gone)."""
    out = []
    for blk in md.parse(src):
        if blk.type == "inline":
            for t in blk.children:
                if t.type in ("text", "code_inline"):
                    out.append(t.content)
                elif t.type in ("softbreak", "hardbreak"):
                    out.append("\n")
            out.append("\n")
    return "".join(out).rstrip("\n")


report = []
for label, src in [
    ("each line its own paragraph", "\n\n".join(true_ct.split("\n"))),
    ("one paragraph, hard line breaks", "  \n".join(true_ct.split("\n"))),
]:
    vis = visible_text(src)
    ok = vis == posted
    report.append(f"{label}: rendered text == posted ciphertext -> {ok}")
    if not ok:
        # first mismatch
        i = next((k for k in range(min(len(vis), len(posted))) if vis[k] != posted[k]), None)
        report.append(f"   first mismatch at {i}: rendered {vis[i-20:i+20]!r} posted {posted[i-20:i+20]!r}")

# where the italic spans fall (one-paragraph-per-line version)
spans = []
for blk in md.parse("\n\n".join(true_ct.split("\n"))):
    if blk.type == "inline":
        inside, cur = False, []
        for t in blk.children:
            if t.type == "em_open":
                inside, cur = True, []
            elif t.type == "em_close":
                inside = False
                spans.append("".join(cur))
            elif inside and t.type == "text":
                cur.append(t.content)
report.append(f"\nitalic spans produced: {len(spans)} (= {2*len(spans)} asterisks removed)")
for s in spans:
    report.append(f"  *{s}*   ->  {solve.decode(s)!r}")

n_true = true_ct.count("*")
n_post = posted.count("*")
report.append(f"\nG symbols: {n_true} in correct encipherment, {n_post} in the post, "
              f"{n_true - n_post} missing")

txt = "\n".join(report)
print(txt)
with open(os.path.join(ROOT, "results", "markdown_italics_check.txt"), "w") as f:
    f.write(txt + "\n")
json.dump({"spans": spans, "lines": report[:4], "n_true": n_true, "n_post": n_post},
          open(os.path.join(ROOT, "results", "markdown_check.json"), "w"), ensure_ascii=False, indent=1)
