#!/usr/bin/env python3
"""Build ../index.html from report_template.html, the grid transcription and the result files."""
import html, json, os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import load_grid, num2let, lower_diagonals, upper_cells, ROOT, RES, NR, NC

POEM = ["WRITTEN BY A STRANGER", "YOU DONT KNOW MY NAME", "NO MEANING IN THE STAMPS MARK",
        "MY SUMMERS DROWN IN RAIN", "IM THANKFUL IM NOT BOUND HERE", "MY SOUL WAS MADE TO ROAM",
        "AND MAYBE WE WILL MEET THERE IN OUR ETERNAL HOME"]
CLOCK = [1, 24, 11, 6, 2, 13, 22, 11, 20, 21]
# spokes: clock number -> box values outward; labelled boxes as printed on the paper
SPOKES = [(24, [25, 26]), (11, [12]), (6, [7, 8, 9, 10]), (2, [3, 4, 5]), (13, [14, 15, 16, 17, 18, 19])]
LABELLED = {26, 9, 17, 19}

g = load_grid()
order = lower_diagonals()
flat = "".join(l.replace(" ", "") for l in POEM)
text = "".join(num2let(g[r][c]) for r, c in order)
assert text.startswith(flat) and len(flat) == 161

role = [[None] * NC for _ in range(NR)]
k = 0
for li, line in enumerate(POEM):
    for _ in line.replace(" ", ""):
        r, c = order[k]
        role[r][c] = {"t": "p", "line": li, "i": k}
        k += 1
for j in range(k, len(order)):
    r, c = order[j]
    role[r][c] = {"t": "x", "i": j}
for r, c in upper_cells():
    role[r][c] = {"t": "f"}

cnt_poem = collections.Counter(g[r][c] for r, c in order[:161])
cnt_left = collections.Counter(g[r][c] for r, c in order[161:])
cnt_fill = collections.Counter(g[r][c] for r, c in upper_cells() if g[r][c] is not None)

where = {}
for i, n in enumerate(CLOCK):
    where.setdefault(n, []).append("clock, position %d" % (i + 1))
for base, vals in SPOKES:
    for j, v in enumerate(vals):
        where.setdefault(v, []).append("box %d out from clock %d%s" % (j + 1, base, " (labelled on paper)" if v in LABELLED else " (empty on paper)"))

rows = []
for n in range(1, 27):
    L = num2let(n)
    w = "; ".join(where.get(n, ["<span class='bad'>nowhere: no clock number, no box</span>"]))
    rows.append('<tr data-n="%d"><td class="num mono"><b>%d</b></td><td class="mono"><b>%s</b></td><td class="small">%s</td>'
                '<td class="num">%d</td><td class="num">%d</td><td class="num">%d</td></tr>'
                % (n, n, L, w, cnt_poem.get(n, 0), cnt_left.get(n, 0), cnt_fill.get(n, 0)))

# static transcription table (numbers)
tr = []
tr.append("<tr><th></th>" + "".join("<th class='num'>%d</th>" % (c + 1) for c in range(NC)) + "</tr>")
for r in range(NR):
    cells = []
    for c in range(NC):
        v = g[r][c]
        cls = "f" if c > r else ("x" if role[r][c]["t"] == "x" else "p")
        cells.append("<td class='%s'>%s</td>" % (cls, "&nbsp;" if v is None else v))
    tr.append("<tr><th class='num'>%d</th>%s</tr>" % (r + 1, "".join(cells)))


def res(name):
    return html.escape(open(os.path.join(RES, name)).read().rstrip())


data = {"grid": g, "role": role, "order": order, "poem": POEM, "clock": CLOCK,
        "spokes": SPOKES, "labelled": sorted(LABELLED)}
tpl = open(os.path.join(HERE, "report_template.html")).read()
style = open(os.path.join(HERE, "base_style.css")).read()
out = (tpl.replace("{{STYLE}}", style)
          .replace("{{KEY_ROWS}}", "\n".join(rows))
          .replace("{{GRID_TABLE}}", "\n".join(tr))
          .replace("{{DATA_JSON}}", json.dumps(data, separators=(",", ":")))
          .replace("{{RES_UPPER_STATS}}", res("upper_stats.txt"))
          .replace("{{RES_STRUCTURE}}", res("upper_structure.txt"))
          .replace("{{RES_ATTACKS}}", res("upper_attacks.txt"))
          .replace("{{RES_VIG}}", res("vigenere_climb.txt"))
          .replace("{{RES_CORPUS}}", res("poem_corpus_scan.txt"))
          .replace("{{RES_DECODED}}", res("decoded_grid.txt")))
assert "{{" not in out, out[out.index("{{"):out.index("{{") + 40]
open(os.path.join(ROOT, "index.html"), "w").write(out)
print("wrote index.html", len(out), "bytes")
