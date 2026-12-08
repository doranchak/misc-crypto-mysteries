"""Fill template.html -> index.html (embeds the letter-bigram table used by the decoder).

Run from the repo root:
    /opt/homebrew/bin/python3.11 zodiacfinders-blog-cipher/build_report.py
"""
import json
import os
import string
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "work"))
import solve  # noqa: E402  (bigram model from /usr/share/dict/words)

rows = "^" + string.ascii_uppercase
cols = string.ascii_uppercase + "$"
table = [[round(solve.LP[a + b] * 10) for b in cols] for a in rows]
html = open(os.path.join(HERE, "template.html")).read()
assert "/*BIGRAM*/null" in html
html = html.replace("/*BIGRAM*/null", json.dumps(table, separators=(",", ":")))
open(os.path.join(HERE, "index.html"), "w").write(html)
print("wrote index.html", len(html), "bytes")
