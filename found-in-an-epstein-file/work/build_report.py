#!/usr/bin/env python3
"""Build ../index.html from template.html + results.json + glyph_boxes.json + thread.json.

  /opt/homebrew/bin/python3.11 work/make_images.py <reddit jpeg>   (once: crops + glyph boxes)
  /opt/homebrew/bin/python3.11 work/solve.py                        (results.json)
  /opt/homebrew/bin/python3.11 work/build_report.py                 (index.html)
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
import solve  # noqa: E402  (re-runs the solve, cheap)
from gsm import BASIC, EXT, encode, to_bits  # noqa: E402

res = json.load(open(os.path.join(HERE, "results.json")))
boxes = json.load(open(os.path.join(HERE, "glyph_boxes.json")))
thread = json.load(open(os.path.join(HERE, "thread.json")))

PLAIN = res["forward"]["plaintext"]
plain_sept = encode(PLAIN)
recv = [int(x, 16) for x in res["forward"]["received_septets_hex"].split()]
pbits = to_bits(plain_sept)

# ---- per-septet rows: plaintext letter i, received septet i (= bits 2..6 of letter i + bits 0..1 of letter i+1)
screen_of = {}            # received septet index -> screen glyph index (or None if hidden)
j, i = 0, 0
kind = {}
while i < len(recv):
    v = recv[i]
    if v == 0x1B and i + 1 < len(recv) and recv[i + 1] in EXT:
        screen_of[i] = j; screen_of[i + 1] = j; kind[i] = "escext"; kind[i + 1] = "ext"
        i += 2; j += 1
    elif v == 0x1B:
        screen_of[i] = None; kind[i] = "hidden"; i += 1
    else:
        screen_of[i] = j; kind[i] = "plain"; i += 1; j += 1
assert j == len(boxes)

rows = []
for i, ch in enumerate(PLAIN):
    v = recv[i]
    rows.append({
        "p": ch, "pv": "%02X" % plain_sept[i], "pb": pbits[7 * i:7 * i + 7],
        "r": "%02X" % v, "rb": format(v, "07b")[::-1],
        "rc": EXT[recv[i + 1]] if kind[i] == "escext" else ("" if kind[i] in ("hidden", "ext") else BASIC[v]),
        "k": kind[i], "g": screen_of[i],
    })

# ---- repair steps, as text with per-character flags
def diffmark(a, b):
    """mark chars of b that differ from target a (simple position compare after alignment)."""
    import difflib
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    marks = [0] * len(b)
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op != "equal":
            for x in range(b0, b1):
                marks[x] = 1
    return marks

target = PLAIN
trace = res["blind"]["trace"]
steps = [
    {"t": "Screen as transcribed", "s": res["screen"],
     "note": "47 visible characters = 48 GSM septets (the '{' is ESC + 0x28)."},
    {"t": "Realign by 2 bits", "s": res["hillac"],
     "note": "u/hillac's step: re-split the septet stream 2 bits earlier. Mostly English, 6 places still wrong."},
]
prev = set()
for t in trace[1:]:
    new = sorted(set(t["esc"]) - prev)
    prev = set(t["esc"])
    steps.append({"t": "+ hidden ESC #%d" % len(prev), "s": t["text"],
                  "note": "ESC (0x1B) inserted before screen septet %s." % ", ".join(map(str, new))})
steps[-1]["note"] += " Each inserted septet is 0x1B (ESC). ESC followed by a code that is not in the extension table is not drawn, so the transcription could not contain it."
steps.insert(2, {"t": "+ ';' under the caption", "s": trace[0]["text"],
                 "note": "The last line's lower half is under the video caption, so the transcribed ':' can be ';'. The bits require ';' ('ajyway' becomes 'anyway')."})
steps.append({"t": "+ first letter", "s": PLAIN,
              "note": "Only bits 2..6 of the first letter survive. They allow ¿, a, b or c: 'cause'."})
for s in steps:
    s["m"] = diffmark(target, s["s"])

# ---- compact trigram table for the JS decoder (same model as solve.py)
ALPH = " abcdefghijklmnopqrstuvwxyz"
Q = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"
tri_s = []
for a in ALPH:
    for b in ALPH:
        den = solve.bi[a + b] + 0.1 * solve.V
        for c in ALPH:
            lp = math.log((solve.tri[a + b + c] + 0.1) / den)
            q = min(63, max(0, int(round(-lp * 4))))
            tri_s.append(Q[q])
tri_s = "".join(tri_s)

comments = []
for c in thread["comments"]:
    comments.append({k: c[k] for k in ("author", "utc", "score", "body", "id")})

data = {
    "screen": res["screen"], "lines": res["screen_lines"], "boxes": boxes, "rows": rows,
    "steps": steps, "shifts": res["shifts"], "blind": res["blind"],
    "first": res["first_letter_candidates"], "forward": res["forward"],
    "colons": res["colon_sources"], "tri": tri_s, "basic": BASIC,
    "ext": {"%d" % k: v for k, v in EXT.items()}, "post": thread["post"], "comments": comments,
}
tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
html = tpl.replace("/*__DATA__*/null", blob)
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(html)
print("wrote index.html", len(html), "bytes")
