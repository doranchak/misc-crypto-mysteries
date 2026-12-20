# Emit the two full key tables (letter -> gray level per key phase, gray level -> letter per phase) as HTML rows.
# usage: python -I build_key_tables.py out.html
import sys
KEY = "aehiwe"
k = [ord(c) - 97 for c in KEY]
def sw(v):
    g = round(v * 255 / 25)
    return f'<span class="sw" style="background:rgb({g},{g},{g})"></span>'
out = ["<!-- table 1: letter -> value -->"]
for L in range(26):
    cells = "".join(f'<td class="n">{sw((L - kk) % 26)}{(L - kk) % 26}</td>' for kk in k)
    out.append(f'<tr><td class="L">{chr(65 + L)}</td>{cells}</tr>')
out.append("<!-- table 2: value -> letter -->")
for v in range(26):
    cells = "".join(f'<td class="L2">{chr(65 + (v + kk) % 26)}</td>' for kk in k)
    out.append(f'<tr><td class="n">{sw(v)}{v}</td>{cells}</tr>')
open(sys.argv[1], "w").write("\n".join(out) + "\n")
print("rows:", len(out) - 2)
