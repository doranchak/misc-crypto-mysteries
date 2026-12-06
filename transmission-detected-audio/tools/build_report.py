"""Inline data/analysis.json into template.html -> index.html (so the page also works opened from disk)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = json.load(open(os.path.join(ROOT, "data", "analysis.json")))
tpl = open(os.path.join(ROOT, "template.html"), encoding="utf-8").read()
assert "/*__ANALYSIS__*/null" in tpl
out = tpl.replace("/*__ANALYSIS__*/null", json.dumps(data, separators=(",", ":")).replace("</", "<\\/"))
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(out)
print("wrote index.html", len(out), "bytes")
