#!/usr/bin/env python3
"""Build ../index.html from report_template.html (fills in the stylesheet and c)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
tpl = open(os.path.join(HERE, "report_template.html")).read()
style = open(os.path.join(HERE, "base_style.css")).read()
c = open(os.path.join(HERE, "..", "src", "ciphertext.txt")).read().strip()
assert c.isdigit()
html = tpl.replace("{{STYLE}}", style).replace("{{C}}", c)
assert "{{" not in html
open(os.path.join(HERE, "..", "index.html"), "w").write(html)
print("wrote index.html", len(html), "bytes")
