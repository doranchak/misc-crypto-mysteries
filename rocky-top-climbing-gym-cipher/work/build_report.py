#!/usr/bin/env python3
"""Build ../index.html from the decoded data (run after resolve.py)."""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decode import LINES, CLUES, groups, readings, expand
from encode_check import code, encode

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PT = json.load(open(os.path.join(ROOT, "results", "plaintext.json")))["plaintext"]
LET = "ROCKYTOP"
assert encode(PT) == "".join(LINES)

# ---------- full key table: character -> trigram ----------
CHARS = [chr(65 + i) for i in range(26)] + [chr(97 + i) for i in range(26)] + [" ", ".", ","]
board_groups = groups("".join(LINES))
pt_count = {c: PT.count(c) for c in CHARS}


def tri_of(ch):
    return "".join(LET[d] for d in code(ch))


def shared(ch):
    t = tri_of(ch)
    return [c for c in CHARS if c != ch and tri_of(c) == t]


def show(c):
    return {" ": "space", ".": "period", ",": "comma"}.get(c, c)


rows = []
for ch in CHARS:
    f, a, b = code(ch)
    v = 8 * a + b
    sh = shared(ch)
    cls = ' class="amb"' if sh else ""
    rows.append(
        f"<tr><td class=L>{html.escape(show(ch))}</td><td class=mono>{f}{a}{b}</td>"
        f"<td class=n>{v}</td><td class=tri{cls}>{tri_of(ch)}</td>"
        f"<td class=small>{', '.join(show(s) for s in sh) or '&ndash;'}</td>"
        f"<td class=n>{pt_count[ch] or ''}</td></tr>")
KEY_ROWS = "\n".join(rows)

# ---------- trigram -> character(s), every trigram on the board + clues ----------
seen = {}
for t in board_groups:
    seen.setdefault(t, [0, 0])[0] += 1
for v in CLUES.values():
    for t in groups(v):
        seen.setdefault(t, [0, 0])[1] += 1
chosen = {}
for t, ch in zip(board_groups, PT):
    chosen.setdefault(t, set()).add(ch)
for k, v in CLUES.items():
    for t, ch in zip(groups(v), k.capitalize()):
        chosen.setdefault(t, set()).add(ch)
trows = []
for t in sorted(seen, key=lambda t: (t[0] != "Y", t)):
    rd = readings(t)
    used = chosen.get(t, set())
    cells = " ".join(
        f"<b>{html.escape(show(r))}</b>" if r in used else f"<span class=muted>{html.escape(show(r))}</span>"
        for r in rd)
    trows.append(f"<tr><td class=tri>{t}</td><td>{cells}</td><td class=n>{seen[t][0]}</td>"
                 f"<td class=n>{seen[t][1] or ''}</td></tr>")
TRI_ROWS = "\n".join(trows)

# ---------- word list for the in-page decoder (top 20000 Norvig words) ----------
words = [l.split()[0] for l in open(os.path.join(HERE, "count_1w_top50k.txt"))][:20000]
WORDS = " ".join(words)

tpl = open(os.path.join(HERE, "template.html")).read()
out = (tpl.replace("%%KEY_ROWS%%", KEY_ROWS)
          .replace("%%TRI_ROWS%%", TRI_ROWS)
          .replace("%%LINES%%", json.dumps(LINES))
          .replace("%%CLUES%%", json.dumps(CLUES))
          .replace("%%PT%%", json.dumps(PT))
          .replace("%%WORDS%%", WORDS))
open(os.path.join(ROOT, "index.html"), "w").write(out)
print("wrote index.html", len(out), "bytes;", len(trows), "trigram rows;", len(rows), "key rows")
