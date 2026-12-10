#!/usr/bin/env python3
"""Copy transcription.json into index.html's <script id="data"> block.
Run from the report folder after work/decode.py:  python3 work/build_report.py"""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = json.load(open(os.path.join(ROOT, "transcription.json")))
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
p = os.path.join(ROOT, "index.html")
html = open(p).read()
html, n = re.subn(r'(<script id="data" type="application/json">)(.*?)(</script>)',
                  lambda m: m.group(1) + "\n" + blob + "\n" + m.group(3), html, count=1, flags=re.S)
assert n == 1
open(p, "w").write(html)
print("index.html updated,", len(blob), "bytes of data")
