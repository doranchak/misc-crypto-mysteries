"""Build index.html for the aikoncwd barcode + golden-spiral challenges report.

Run from anywhere:  python3.11 -I work/build_report.py <report folder>
Reads results/*.json written by the analysis scripts and embeds the data the visualizers need.
"""
import sys, json, html, os, importlib.util

root = sys.argv[1]
R = lambda *p: os.path.join(root, *p)
spec = importlib.util.spec_from_file_location("code128", R("work", "code128.py"))
c128 = importlib.util.module_from_spec(spec); spec.loader.exec_module(c128)

grid = json.load(open(R("results", "grid.json")))
viz = json.load(open(R("results", "spiral_viz.json")))
top, left = grid["top"], grid["left"]
dt, dl = c128.decode(top), c128.decode(left)
esc = html.escape

def bchar(v):
    if v < 95: return chr(v + 32)
    return {95: "DEL", 96: "FNC3", 97: "FNC2", 98: "Shift A", 99: "Code C", 100: "FNC4", 101: "Code A",
            102: "FNC1", 103: "Start A", 104: "Start B", 105: "Start C", 106: "Stop"}[v]

def bars(mods, h=16, w=2):
    """inline SVG of a module string"""
    rects = "".join('<rect x="%d" width="%d" height="%d"/>' % (i * w, w, h) for i, m in enumerate(mods) if m == "1")
    return '<svg class="bars" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (len(mods) * w, h, len(mods) * w, h, rects)

# ---------- Code 128 full table (3 columns) ----------
used_top = set(dt["values"]); used_left = set(dl["values"])
rows = []
for v in range(107):
    mods = c128.PAT[v]
    tag = []
    if v in used_top: tag.append("top")
    if v in used_left: tag.append("left")
    if v == 106: tag = ["top", "left"]
    if v == dt["checksum"]: tag = [x if x != "top" else "top checksum" for x in tag]
    if v == dl["checksum"]: tag = [x if x != "left" else "left checksum" for x in tag]
    cls = ' class="hit"' if tag else ""
    ch = bchar(v)
    chs = '<code>%s</code>' % esc(ch) if len(ch) == 1 else '<span class="muted">%s</span>' % ch
    if ch == " ": chs = '<span class="muted">space</span>'
    rows.append('<tr%s><td class="n">%d</td><td>%s</td><td class="mono small">%s</td><td>%s</td><td class="small">%s</td></tr>'
                % (cls, v, bars(mods, 14, 2), c128.WIDTHS[v], chs, " + ".join(tag)))
third = (len(rows) + 2) // 3
c128_tables = "".join('<table class="k128"><tr><th class="n">val</th><th>bars</th><th>widths</th><th>set B</th><th>used</th></tr>%s</table>'
                      % "".join(rows[i:i + third]) for i in range(0, len(rows), third))

def sym_table(mods, d, name):
    out = ['<table><tr><th>#</th><th>modules</th><th>bars</th><th class="n">value</th><th>meaning</th></tr>']
    body = mods[:-13]
    for k in range(len(body) // 11):
        m = body[k * 11:(k + 1) * 11]; v = d["values"][k]
        if k == 0: mean = "Start B (switch to character set B)"
        elif k == len(body) // 11 - 1:
            mean = "checksum: (104 + Σ i·v<sub>i</sub>) mod 103 = %d &check;" % d["checksum_calc"]
        else: mean = "<b class=\"ch\">%s</b> &nbsp;<span class=\"muted\">(value %d + 32 = ASCII %d)</span>" % (esc(chr(v + 32)), v, v + 32)
        out.append('<tr><td class="n">%d</td><td class="mono small">%s</td><td>%s</td><td class="n">%d</td><td>%s</td></tr>' % (k, m, bars(m, 14, 2), v, mean))
    out.append('<tr><td class="n">%d</td><td class="mono small">%s</td><td>%s</td><td class="n">106</td><td>Stop (13 modules)</td></tr></table>'
               % (len(body) // 11, mods[-13:], bars(mods[-13:], 14, 2)))
    return "".join(out)

# ---------- hex interleave table ----------
p1 = "66677266627637456"; p2 = "9d752e3fdf8191959"
hexrows = "".join('<tr><td class="n">%d</td><td class="mono">%s</td><td class="mono">%s</td><td class="mono">0x%s%s</td><td><b class="ch">%s</b></td></tr>'
                  % (i + 1, a, b, a, b.upper(), esc(chr(int(a + b, 16)))) for i, (a, b) in enumerate(zip(p1, p2)))
stage2_text = "".join(chr(int(a + b, 16)) for a, b in zip(p1, p2))
assert stage2_text == "imgur.com/xa9qIUi", stage2_text

# ---------- spiral tables ----------
toks = viz["tokens"]
chain = sorted([t for t in toks if t["msg"] is not None], key=lambda t: t["msg"])
def chdisp(h):
    v = int(h, 16)
    if 32 < v < 127: return '<b class="ch">%s</b>' % esc(chr(v))
    return '<span class="muted">%s</span>' % ({0: "NUL"}.get(v, "0x%02X" % v))
sprows = "".join('<tr%s><td class="n">%d</td><td class="mono">%s</td><td>%s</td><td class="n">%d</td><td class="n">%d</td><td class="n">%.1f</td><td class="small">%s</td></tr>'
                 % (' class="pad"' if t.get("pad") else "", t["msg"] + 1, t["text"], chdisp(t["text"].rjust(2, "0")),
                    round(t["cx"]), round(t["cy"]), t["dist"],
                    "padding on the spiral's inward continuation (not used in the fit)" if t.get("pad") else "")
                 for t in chain)
msg_text = "".join(chr(int(t["text"], 16)) for t in chain if not t.get("pad"))
assert msg_text == "https://i.imgur.com/vUPuYAs.png", msg_text
n_complete = sum(1 for t in toks if "?" not in t["text"])
n_partial = len(toks) - n_complete
n_msg = sum(1 for t in chain if not t.get("pad")); n_pad = sum(1 for t in chain if t.get("pad"))
n_decoy = n_complete - n_msg - n_pad
# all tokens, reading order (rows of ~40 px, left to right)
allt = sorted(toks, key=lambda t: (round(t["cy"] / 40), t["cx"]))
def role(t):
    if "?" in t["text"]: return '<span class="muted">cut off at edge</span>'
    if t.get("pad"): return '<span class="padc">padding #%d</span>' % (t["msg"] + 1)
    if t["msg"] is not None: return '<span class="msgc">message #%d</span>' % (t["msg"] + 1)
    return "decoy"
allrows = "".join('<tr><td class="mono">%s</td><td class="n">%d</td><td class="n">%d</td><td class="n">%s</td><td class="small">%s</td></tr>'
                  % (esc(t["text"]), round(t["cx"]), round(t["cy"]),
                     "" if "?" in t["text"] else ("%d" % int(t["text"], 16)), role(t)) for t in allt)

data = {"top": top, "left": left, "widths": c128.WIDTHS, "viz": viz}
HTML = open(R("work", "report_template.html")).read()
for k, v in {"C128_TABLES": c128_tables, "SYM_TOP": sym_table(top, dt, "top"), "SYM_LEFT": sym_table(left, dl, "left"),
             "HEXROWS": hexrows, "SPROWS": sprows, "ALLROWS": allrows, "DATA": json.dumps(data, separators=(",", ":")),
             "TOP_TXT": esc(dt["text"]), "LEFT_TXT": esc(dl["text"]),
             "N_COMPLETE": str(n_complete), "N_PARTIAL": str(n_partial), "N_MSG": str(n_msg), "N_PAD": str(n_pad),
             "N_DECOY": str(n_decoy), "GROWTH": "%.3f" % viz["growth"],
             "TOP_BITS": " ".join(top[i:i + 11] for i in range(0, 99, 11)) + " " + top[99:],
             "LEFT_BITS": " ".join(left[i:i + 11] for i in range(0, 99, 11)) + " " + left[99:]}.items():
    HTML = HTML.replace("{{%s}}" % k, v)
assert "{{" not in HTML, HTML[HTML.index("{{"):HTML.index("{{") + 40]
open(R("index.html"), "w").write(HTML)
print("wrote", R("index.html"), len(HTML), "bytes; tokens", n_complete, "complete +", n_partial, "partial; msg", n_msg, "pad", n_pad, "decoys", n_decoy)
