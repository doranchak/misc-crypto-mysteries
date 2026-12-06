#!/usr/bin/env python3
"""Assemble index.html from report_template.html + data.json + hillclimb/*.json."""
import json, os
import analysis as A

HERE = os.path.dirname(os.path.abspath(__file__))
load = lambda p: json.load(open(os.path.join(HERE, p)))

data = load("data.json")
glyphs = [A.unkey(k) for k in data["glyphs"]]

# mirror pairs: palindromic 7-blocks (left-right flip) and the vertical pairs in columns 0-1
mirrors = []
for c0, c1 in ((28, 34), (35, 41)):
    for k in range(3):
        a, b = c0 + k, c1 - k
        assert "fh" in A.relset(glyphs[a], glyphs[b]), (a, b)
        mirrors.append({"a": a, "b": b, "type": "fh"})
for a, b in ((14, 35), (15, 36), (21, 28), (22, 29)):
    assert "fv" in A.relset(glyphs[a], glyphs[b]), (a, b)
    mirrors.append({"a": a, "b": b, "type": "fv"})

html = open(os.path.join(HERE, "report_template.html")).read()
sub = {
    "/*DATA*/": json.dumps(data, separators=(",", ":")),
    "/*LM*/": json.dumps(load("hillclimb/lm_trigram.json"), separators=(",", ":")),
    "/*RES*/": json.dumps(load("hillclimb/results.json"), separators=(",", ":")),
    "/*POS*/": json.dumps([{k: r[k] for k in ("symbols", "real", "z", "letters_correct")}
                           for r in load("hillclimb/positive_control.json")], separators=(",", ":")),
    "/*DIST*/": json.dumps(load("hillclimb/distinct_letters.json"), separators=(",", ":")),
    "/*MIRRORS*/": json.dumps(mirrors, separators=(",", ":")),
    "/*QRJS*/": open(os.path.join(HERE, "qr_decode.js")).read(),     # decoder that runs in the page
}
for k, v in sub.items():
    assert k in html, k
    html = html.replace(k, v)
open(os.path.join(HERE, "index.html"), "w").write(html)
print("wrote index.html", len(html), "bytes")
