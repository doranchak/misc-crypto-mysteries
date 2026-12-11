#!/usr/bin/env python3
"""Build ../index.html from work/ciphertext.txt, work/results.json and
work/common_words.txt.  Run solve.py first (it writes results.json)."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

raw = open(os.path.join(HERE, "ciphertext.txt")).read().split()
ct = [t for t in raw if not t.startswith("{") and not t.endswith("}")]
res = json.load(open(os.path.join(HERE, "results.json")))
resolve = [[b["q_start"], b["q_end"] - b["q_start"]] for b in res["brackets"]]
words = open(os.path.join(HERE, "common_words.txt")).read().split()
verify = res.get("verify", {})

TEMPLATE = open(os.path.join(HERE, "template.html")).read()
html = (TEMPLATE
        .replace("__CT__", json.dumps(" ".join(ct)))
        .replace("__RESOLVE__", json.dumps(resolve))
        .replace("__WORDS__", json.dumps(" ".join(words)))
        .replace("__VERIFY__", "%d/%d" % (verify.get("identical", 0),
                                          verify.get("total", len(ct)))))
open(os.path.join(ROOT, "index.html"), "w").write(html)
print("wrote index.html", len(html), "bytes")
