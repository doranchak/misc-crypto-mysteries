#!/usr/bin/env python3
"""Build ../index.html from template.html + decode.json + glyph_boxes.json + rule_pxlmono.pxl.
Run after pclxl.py and make_images.py:  python3 -I work/build_report.py"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "decode.json"), encoding="utf-8"))
boxes = json.load(open(os.path.join(HERE, "glyph_boxes.json"), encoding="utf-8"))
gs = open(os.path.join(HERE, "rule_pxlmono.pxl"), "rb").read()
data = dict(bytes=d["bytes"], tokens=d["tokens"], rectangle=d["rectangle"],
            job_hex=d["job_hex"], gs_hex=gs.hex(), boxes=boxes)
tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
js = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
assert tpl.count("/*DATA*/null") == 1
out = tpl.replace("/*DATA*/null", js)
open(os.path.join(os.path.dirname(HERE), "index.html"), "w", encoding="utf-8").write(out)
print("index.html", len(out), "bytes")
