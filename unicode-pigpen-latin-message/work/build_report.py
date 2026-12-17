#!/usr/bin/env python3
"""Build ../index.html from report_template.html using the data in solve.py."""
import html, json, os, sys, unicodedata
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solve import CT, GLYPH, SHAPES

WHERE = {}
for i, L in enumerate("ABCDEFGHI"):
    WHERE[L] = "grid 1, " + ["top-left", "top-middle", "top-right", "middle-left", "centre", "middle-right", "bottom-left", "bottom-middle", "bottom-right"][i]
for i, L in enumerate("JKLMNOPQR"):
    WHERE[L] = "grid 2 (dot), " + WHERE["ABCDEFGHI"[i]].split(", ")[1]
for i, L in enumerate("STUV"):
    WHERE[L] = "X 1, " + ["top", "left", "right", "bottom"][i]
cnt = Counter(ch for ch in CT if ch not in " .")
rows = []
for ch, n in cnt.most_common():
    L = GLYPH[ch]
    rows.append(f'<tr><td class="mono" style="font-size:1.3rem">{html.escape(ch)}</td><td class="mono">U+{ord(ch):04X}</td>'
                f'<td class="small">{unicodedata.name(ch).title()}</td><td class="num">{n}</td><td>{WHERE[L]}</td><td class="mono"><b>{L}</b></td></tr>')
tpl = open(os.path.join(HERE, "report_template.html")).read()
style = open(os.path.join(HERE, "base_style.css")).read()
out = (tpl.replace("{{STYLE}}", style)
          .replace("{{GLYPH_ROWS}}", "\n".join(rows))
          .replace("{{CT_JSON}}", json.dumps(CT, ensure_ascii=False))
          .replace("{{SHAPES_JSON}}", json.dumps(SHAPES))
          .replace("{{GLYPH_JSON}}", json.dumps(GLYPH, ensure_ascii=False)))
assert "{{" not in out
open(os.path.join(HERE, "..", "index.html"), "w").write(out)
print("wrote index.html", len(out), "bytes")
