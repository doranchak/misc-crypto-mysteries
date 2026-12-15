#!/usr/bin/env python3
"""Build ../index.html from report_template.html, inlining harman_glossary.json.
Run from this folder after other_codes.py (which writes harman_glossary.json)."""
import json

tpl = open("report_template.html", encoding="utf-8").read()
gl = json.load(open("harman_glossary.json", encoding="utf-8"))
js = json.dumps(gl, ensure_ascii=False, separators=(",", ":"))
assert "{{" not in js and "{%" not in js
html = tpl.replace("__HARMAN_JSON__", js)
for bad in ("{{", "{%"):
    assert bad not in html, bad
open("../index.html", "w", encoding="utf-8").write(html)
print("wrote ../index.html", len(html), "bytes;", len(gl), "Harman entries inlined")
