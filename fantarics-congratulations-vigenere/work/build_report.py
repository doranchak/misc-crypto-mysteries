#!/usr/bin/env python3
"""Build ../index.html from work/template.html, embedding the two posts' raw text
and the IC profile from results/solution.json.   python3 -I work/build_report.py"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
posts = {p["id"]: p["selftext"] for p in json.load(open(os.path.join(ROOT, "src", "posts.json")))["data"]}
sol = json.load(open(os.path.join(ROOT, "results", "solution.json")))
html = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
html = html.replace("__POSTS__", json.dumps(posts, ensure_ascii=False))
html = html.replace("__IC__", json.dumps(sol["ic_by_period"]))
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(html)
print("wrote index.html", len(html), "bytes")
