#!/usr/bin/env python3
"""Build ../index.html from report_template.html, qrlib.js and the solver output."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from puzzle_data import GRID, ROWS, COLUMNS
sol = json.load(open(os.path.join(HERE, "..", "results", "solution.json")))["solutions"]
assert len(sol) == 1 and sol[0]["text"] == "goo.gl/fgkDHX"
tpl = open(os.path.join(HERE, "report_template.html")).read()
out = (tpl.replace("{{STYLE}}", open(os.path.join(HERE, "base_style.css")).read())
          .replace("{{QRLIB}}", open(os.path.join(HERE, "qrlib.js")).read())
          .replace("{{GIVEN}}", json.dumps(GRID))
          .replace("{{ROWS}}", json.dumps(ROWS)).replace("{{COLS}}", json.dumps(COLUMNS))
          .replace("{{ADDED}}", json.dumps(sol[0]["added"])))
assert "{{" not in out
open(os.path.join(HERE, "..", "index.html"), "w").write(out)
print("wrote index.html", len(out), "bytes")
