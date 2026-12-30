#!/usr/bin/env python3
"""Build index.html for r/ciphers 1ij6tr7 (u/MITchELL3800, 6 Feb 2025):
"Hey just wondering if any one can help me with this cipher?"  A Norfolk
"snap dragons" puzzle, hand-copied as 12 sections of rune-like glyphs.

The cipher is a home-made symbol alphabet, one glyph per letter, with five
copying slips. Reading:  MY LOVE FOR NORFOLK / WATCHING / A HYBRID / A CR(A)FT /
HUE / KEEPER / A FOWL / YOU / FOREVER / THE / GUARD(I)AN / IN FLIGHT.

Inputs: transcription.json (82 glyph boxes on sheet.jpg, written by
work/make_transcription.py) and the KEY / READING tables below.

    python3 build_report.py      # -> index.html, decrypt.txt, key.json
"""
import html, json, os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
E = html.escape
T = json.load(open(os.path.join(HERE, "transcription.json"), encoding="utf-8"))

# ------------------------------------------------------------------ glyphs
# token -> (description, clean SVG path on a 40x60 cell)
GLYPH = {
    "LB": ("square bracket open to the right  [", "M28 7H13V53H28"),
    "KB": ("square bracket open to the left  ] (foot may curl)", "M12 7H27V53H12"),
    "G7": ("a 7: top bar, stem down the right side", "M9 9Q10 6 15 6H29V54"),
    "L7": ("a 7 with a crossbar", "M9 9Q10 6 15 6H29V54M20 30H38"),
    "HK": ("stem with a hook over to the right  ɾ", "M14 54V18Q14 6 23 6Q31 6 32 15"),
    "FF": ("hooked stem with a bar at mid-height (an F with a curved top)", "M14 54V18Q14 6 23 6Q31 6 32 15M14 30H28"),
    "LD": ("stem with a slanting foot up to the right  ∟", "M14 6V54L32 36"),
    "V":  ("a plain V", "M9 10L20 52L31 10"),
    "J":  ("long stem with a short hook up-left at the foot  √", "M27 6V54L16 41"),
    "CK": ("a tick mark  ✓", "M7 34L15 50L34 10"),
    "LA": ("stem with two legs at the foot  ᛦ", "M20 6V54M20 38L8 54M20 38L32 54"),
    "K":  ("stem crossed low by a / with a leg down-right (an X missing its upper-left arm)", "M20 6V54M8 54L32 26M20 40L32 54"),
    "XM": ("stem crossed by an X at mid-height  ᚼ", "M20 6V54M8 18L32 42M32 18L8 42"),
    "Y":  ("stem with two arms up at the top  ᛉ", "M20 22V54M8 6L20 22L32 6"),
    "YK": ("ᛉ plus a leg down-right from the fork", "M20 22V54M8 6L20 22L32 6M20 22L31 37"),
    "XT": ("stem with an X at the top", "M20 6V54M8 8L32 30M32 8L8 30"),
    "I":  ("plain stem  |", "M20 6V54"),
    "RX": ("an X whose lower-left arm is doubled", "M9 14L32 50M32 14L9 50M4 42L13 30"),
    "DS": ("two parallel slashes  //", "M7 46L23 14M17 50L33 18"),
    "EE": ("a Latin E", "M30 7H14V53H30M14 30H26"),
    "FS": ("short slash  /  (left half of a split Λ)", "M8 52L19 24"),
    "BS": ("short backslash  \\  (right half of a split Λ, or left half of a split V)", "M21 24L32 52"),
    "ST": ("crossed-out glyph", "M8 10L32 50M32 10L8 50M8 30H32"),
}
SVG_M = "M8 20L17 50M32 20L23 50"     # M: a V drawn as two separate strokes
SVG_W = "M8 50L17 22M23 22L32 50"     # W: a Λ drawn as two separate strokes

# letter -> (glyph tokens, status, note)
KEY = [
    ("A", ["LB"], "confirmed", "also the three lone one-letter lines “A”"),
    ("B", [], "unseen", "not written correctly: HYBRID has the L glyph in its place"),
    ("C", ["G7"], "confirmed", "WATCHING, CR(A)FT. The same 7 with a crossbar is L"),
    ("D", ["I"], "confirmed", "HYBRID, GUARD(I)AN"),
    ("E", ["LD", "V"], "confirmed", "∟ seven times; the plain V once (KEEPER)"),
    ("F", ["J", "CK"], "confirmed", "√ in FOREVER/FOWL/FLIGHT, ✓ in FOR/NORFOLK: the same tick, stem upright or slanted"),
    ("G", ["LA"], "confirmed", "WATCHING, FLIGHT, GUARD(I)AN"),
    ("H", ["K"], "confirmed", "WATCHING, HYBRID, HUE, THE, FLIGHT"),
    ("I", ["XM"], "confirmed", "WATCHING, HYBRID, IN, FLIGHT"),
    ("J", [], "unseen", ""),
    ("K", ["KB"], "confirmed", "NORFOLK, KEEPER"),
    ("L", ["L7"], "confirmed", "NORFOLK, FOWL, FLIGHT (+ HYBRID's B); LOVE has it without the crossbar"),
    ("M", ["BS+FS"], "probable", "MY: a V written as two separate strokes, each given its own blank"),
    ("N", ["FF"], "confirmed", "NORFOLK, WATCHING, GUARD(I)AN, IN"),
    ("O", ["HK"], "confirmed", "LOVE, FOR, NORFOLK ×2, FOWL, YOU, FOREVER"),
    ("P", ["EE"], "probable", "KEEPER only"),
    ("Q", [], "unseen", ""),
    ("R", ["RX"], "confirmed", "FOR, NORFOLK, HYBRID, CR(A)FT, KEEPER, FOREVER ×2, GUARD(I)AN"),
    ("S", [], "unseen", ""),
    ("T", ["Y"], "confirmed", "WATCHING, CR(A)FT, THE, FLIGHT"),
    ("U", ["YK"], "confirmed", "HUE, YOU, GUARD(I)AN"),
    ("V", ["XT"], "confirmed", "LOVE, FOREVER"),
    ("W", ["FS+BS"], "probable", "WATCHING, FOWL: a Λ written as two separate strokes, each given its own blank"),
    ("X", [], "unseen", ""),
    ("Y", ["DS"], "confirmed", "MY, HYBRID, YOU"),
    ("Z", [], "unseen", ""),
]

# Reading of every line: list of (glyph indices, letter or '' for struck, slip-note)
# indices are transcription.json "i" values (1-based, sheet order).
def g(*ix):
    return list(ix)

READING = {
 ("S1", 1): ("MY", [(g(1, 2), "M"), (g(3), "Y")]),
 ("S1", 2): ("LOVE", [(g(4), "L*"), (g(5), "O"), (g(6), "V"), (g(7), "E")]),
 ("S1", 3): ("FOR", [(g(8), "F"), (g(9), "O"), (g(10), "R")]),
 ("S1", 4): ("NORFOLK", [(g(11), "N"), (g(12), "O"), (g(13), "R"), (g(14), "F"), (g(15), "O"), (g(16), "L"), (g(17), "K")]),
 ("S2", 1): ("WATCHING", [(g(18, 19), "W"), (g(20), "A"), (g(21), "T"), (g(22), "C"), (g(23), "H"), (g(24), "I"), (g(25), "N"), (g(26), "G")]),
 ("S3", 1): ("A", [(g(27), "A")]),
 ("S3", 2): ("HYBRID", [(g(28), "H"), (g(29), "Y"), (g(30), "B*"), (g(31), "R"), (g(32), "I"), (g(33), "D")]),
 ("S4", 1): ("A", [(g(34), "A")]),
 ("S4", 2): ("CR(A)FT", [(g(35), "C"), (g(36), "R"), ([], "A*"), (g(37), "F"), (g(38), "T")]),
 ("S5", 1): ("HUE", [(g(39), "H"), (g(40), "U"), (g(41), "E")]),
 ("S6", 1): ("KEEPER", [(g(42), "K"), (g(43), "E"), (g(44), "E"), (g(45), "P"), (g(46), "-"), (g(47), "E"), (g(48), "R")]),
 ("S7", 1): ("A", [(g(49), "A")]),
 ("S7", 2): ("FOWL", [(g(50), "F"), (g(51), "O"), (g(52, 53), "W"), (g(54), "L")]),
 ("S8", 1): ("YOU", [(g(55), "Y"), (g(56), "O"), (g(57), "U")]),
 ("S9", 1): ("FOREVER", [(g(58), "F"), (g(59), "O"), (g(60), "R"), (g(61), "E"), (g(62), "V"), (g(63), "E"), (g(64), "R")]),
 ("S10", 1): ("THE", [(g(65), "T"), (g(66), "H"), (g(67), "E")]),
 ("S11", 1): ("GUARD(I)AN", [(g(68), "G"), (g(69), "U"), (g(70), "A"), (g(71), "R"), (g(72), "D"), ([], "I*"), (g(73), "A"), (g(74), "N")]),
 ("S12", 1): ("IN", [(g(75), "I"), (g(76), "N")]),
 ("S12", 2): ("FLIGHT", [(g(77), "F"), (g(78), "L"), (g(79), "I"), (g(80), "G"), (g(81), "H"), (g(82), "T")]),
}
SLIPS = [
    ("S1", "LOVE", "The L is a plain 7, which is C (WATCHING, CR(A)FT). Everywhere else L is the 7 with a crossbar. Read literally the line is “COVE”."),
    ("S3", "HYBRID", "The third glyph is the 7 with a crossbar, which is L (NORFOLK, FOWL, FLIGHT). “HYLRID” is not a word. B's own glyph never appears."),
    ("S4", "CR(A)FT", "Only four glyphs follow the lone “A”: C R F T. A letter is missing, most likely the A of CRAFT."),
    ("S6", "KEEPER", "The OP crossed out the fifth glyph. The E after it is a plain V, not the usual ∟, and P is a Latin-looking E. The OP already guessed KEEPER."),
    ("S11", "GUARD(I)AN", "There are seven glyphs: G U A R D A N. The I is missing. This is the line the r/ciphers commenter read as SPARTAN (see below)."),
]

# ------------------------------------------------------------------ derived
BYI = {x["i"]: x for x in T}
TOK2L = {}
for L, toks, st, note in KEY:
    for t in toks:
        if "+" not in t:
            TOK2L[t] = L
glyph_letter = {}
glyph_word = {}
glyph_slip = {}
for (sec, ln), (word, cells) in READING.items():
    for ix, let in cells:
        for i in ix:
            glyph_letter[i] = let.rstrip("*")
            glyph_word[i] = word
            if let.endswith("*") or let == "-":
                glyph_slip[i] = True
assert sorted(glyph_letter) == list(range(1, len(T) + 1)), "every glyph must be read"

# check the key against the reading (slips excepted)
for (sec, ln), (word, cells) in READING.items():
    for ix, let in cells:
        if len(ix) == 1 and not let.endswith("*") and let != "-":
            tok = BYI[ix[0]]["token"]
            assert TOK2L.get(tok) == let, (sec, ln, tok, let)

SECTIONS = []
for sec in ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10", "S11", "S12"]:
    lines = sorted(k[1] for k in READING if k[0] == sec)
    SECTIONS.append((sec, [(ln, READING[(sec, ln)]) for ln in lines]))
COLUMN = {s: ("left" if int(s[1:]) <= 6 else "right") for s, _ in SECTIONS}

plain_lines = []
for sec, lines in SECTIONS:
    plain_lines.append(" / ".join(w for ln, (w, c) in lines))
with open(os.path.join(HERE, "decrypt.txt"), "w", encoding="utf-8") as f:
    f.write("# r/ciphers 1ij6tr7: one line per section, in sheet order (left column, then right)\n")
    f.write("# (X) = letter missing from the copy\n")
    for sec, txt in zip([s for s, _ in SECTIONS], plain_lines):
        f.write(f"{sec}\t{txt}\n")

tok_count = Counter(x["token"] for x in T)
key_json = {L: {"glyphs": toks, "status": st, "note": note} for L, toks, st, note in KEY}
key_json["_glyphs"] = {t: {"desc": d, "svg": p, "count": tok_count.get(t, 0)} for t, (d, p) in GLYPH.items()}
json.dump(key_json, open(os.path.join(HERE, "key.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)


# ------------------------------------------------------------------ html helpers
def svg(path, size=30, cls="gl"):
    h = size * 1.5
    return (f'<svg class="{cls}" viewBox="0 0 40 60" width="{size}" height="{h:.0f}" aria-hidden="true">'
            f'<path d="{path}"/></svg>')


def letter_svg(L, size=30):
    toks = dict((k[0], k[1]) for k in KEY)[L]
    if not toks:
        return '<span class="unseen">—</span>'
    out = []
    for t in toks:
        if t == "BS+FS":
            out.append(svg(SVG_M, size))
        elif t == "FS+BS":
            out.append(svg(SVG_W, size))
        else:
            out.append(svg(GLYPH[t][1], size))
    return " ".join(out)


def crop(i, h=46):
    x = BYI[i]
    bx, by, bw, bh = x["box"]
    pad = 6
    bx, by, bw, bh = bx - pad, by - pad, bw + 2 * pad, bh + 2 * pad
    s = h / bh
    w = bw * s
    return (f'<span class="crop" data-i="{i}" title="glyph {i}, {E(x["section"])}" '
            f'style="width:{w:.0f}px;height:{h}px;background-size:{2000*s:.0f}px {1500*s:.0f}px;'
            f'background-position:{-bx*s:.0f}px {-by*s:.0f}px"></span>')


def key_rows():
    rows = []
    for L, toks, st, note in KEY:
        idx = []
        for i in range(1, len(T) + 1):
            if glyph_letter[i] == L and not glyph_slip.get(i):
                idx.append(i)
        # pairs (M, W): show each pair once
        if L in ("M", "W"):
            idx = [i for i in idx if BYI[i]["token"] in ("BS", "FS")]
        crops = "".join(crop(i, 40) for i in idx) or '<span class="muted small">not in the copy</span>'
        tag = {"confirmed": "", "probable": '<span class="tag prob">probable</span>',
               "unseen": '<span class="tag uns">not seen</span>'}[st]
        rows.append(f'<tr data-l="{L}"><td class="L">{L}</td><td class="tk">{letter_svg(L)}</td>'
                    f'<td class="crops">{crops}</td><td class="n">{len([i for i in idx if BYI[i]["token"] not in ("FS",)]) if L in ("M","W") else len(idx)}</td>'
                    f'<td class="what">{E(note)}{tag}</td></tr>')
    return "\n".join(rows)


def glyph_rows():
    rows = []
    inv = defaultdict(list)
    for L, toks, st, note in KEY:
        for t in toks:
            for part in t.split("+"):
                inv[part].append(L)
    order = sorted(GLYPH, key=lambda t: -tok_count.get(t, 0))
    for t in order:
        if tok_count.get(t, 0) == 0:
            continue
        d, p = GLYPH[t]
        idx = [x["i"] for x in T if x["token"] == t]
        reads = ", ".join(sorted(set(glyph_letter[i] for i in idx if glyph_letter[i] != "-"))) or "struck out"
        rows.append(f'<tr><td class="tok"><code>{t}</code></td><td class="tk">{svg(p, 26)}</td><td>{E(d)}</td>'
                    f'<td class="n">{len(idx)}</td><td class="crops">{"".join(crop(i, 34) for i in idx)}</td><td class="rd">{E(reads)}</td></tr>')
    return "\n".join(rows)


def section_cards():
    out = []
    for sec, lines in SECTIONS:
        ls = []
        for ln, (word, cells) in lines:
            cs = []
            for ix, let in cells:
                slip = let.endswith("*") or let == "-"
                shown = "·" if let == "-" else let.rstrip("*")
                gl = "".join(crop(i, 38) for i in ix) if ix else '<span class="gap">∅</span>'
                cs.append(f'<span class="cell{" slip" if slip else ""}"><span class="gs">{gl}</span><b>{E(shown)}</b></span>')
            ls.append(f'<div class="ln">{"".join(cs)}</div>')
        word = " / ".join(w for ln, (w, c) in lines)
        out.append(f'<div class="card" id="card-{sec}"><div class="ch"><span class="sn">{sec}</span> '
                   f'<span class="sw">{E(word)}</span> <span class="muted small">({COLUMN[sec]} column)</span></div>{"".join(ls)}</div>')
    return "\n".join(out)


def slip_rows():
    return "\n".join(f'<tr><td>{s}</td><td><b>{E(w)}</b></td><td>{E(t)}</td></tr>' for s, w, t in SLIPS)


VIZ = []
for x in T:
    VIZ.append({"i": x["i"], "s": x["section"], "t": x["token"], "b": x["box"],
                "l": glyph_letter[x["i"]], "w": glyph_word[x["i"]], "x": 1 if glyph_slip.get(x["i"]) else 0})
ENC = {}
for L, toks, st, note in KEY:
    if toks:
        t = toks[0]
        ENC[L] = SVG_M if t == "BS+FS" else SVG_W if t == "FS+BS" else GLYPH[t][1]
PALETTE = [(L, ENC[L]) for L, toks, st, n in KEY if toks]

n_glyph = len(T)
n_letters = sum(1 for (s, l), (w, cells) in READING.items() for ix, let in cells if let != "-")

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Norfolk “snap dragons” glyph cipher (r/ciphers): deciphered</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
  --accent:#7b3f8c;--blue:#2a6f97;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;
  --bad:#b42318;--bad-soft:#fde4e1;--hl:#fde68a;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}
@media (prefers-color-scheme:dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;
  --soft:#22272c;--accent:#d7a6e4;--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018;
  --bad:#f08a80;--bad-soft:#3b1d1a;--hl:#6b5512}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header,main{{max-width:1100px;margin:0 auto;padding:0 22px}}
header{{padding-top:28px}}
h1{{font-size:27px;margin:0 0 4px;letter-spacing:-.01em}}
h2{{font-size:21px;margin:0 0 10px}}
h3{{font-size:16px;margin:18px 0 6px}}
section{{margin-top:42px}}
a{{color:var(--blue)}}
.sub{{color:var(--muted);font-size:14px}}
.status{{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}}
.muted{{color:var(--muted)}} .small{{font-size:13px}}
code{{background:var(--soft);padding:1px 5px;border-radius:4px;font-size:13.5px;font-family:var(--mono)}}
nav.toc{{margin-top:18px;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 16px;font-size:14px}}
nav.toc ol{{margin:4px 0;padding-left:22px;columns:2;column-gap:30px}}
@media (max-width:700px){{nav.toc ol{{columns:1}}}}
.answer{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 20px;font:600 19px/1.9 Georgia,"Times New Roman",serif;letter-spacing:.03em}}
.answer .sep{{color:var(--muted);font-weight:400;margin:0 6px}}
.answer i{{color:var(--warn);font-style:normal}}
.cn{{background:var(--warn-soft);border-left:4px solid var(--warn);padding:10px 14px;border-radius:4px;font-size:14px;margin-top:16px}}
table{{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden;font-size:14px}}
th,td{{padding:6px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}}
th{{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em;vertical-align:bottom}}
tr:last-child td{{border-bottom:0}}
td.L{{font:700 19px var(--mono);color:var(--accent);text-align:center;width:40px}}
td.n,th.n{{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}}
td.what,td.rd{{font-size:13.5px}}
td.rd{{font-weight:600;color:var(--accent);white-space:nowrap}}
td.crops{{line-height:0}}
#key tr[data-l]{{cursor:pointer}}
#key tr.on td{{background:var(--hl)}}
.tag{{display:inline-block;font-size:11px;border-radius:4px;padding:0 5px;margin-left:6px;vertical-align:1px}}
.tag.prob{{background:var(--warn-soft);color:var(--warn);border:1px solid var(--warn)}}
.tag.uns{{background:var(--soft);color:var(--muted);border:1px solid var(--line)}}
.unseen{{color:var(--muted)}}
svg.gl path{{fill:none;stroke:currentColor;stroke-width:3.2;stroke-linecap:round;stroke-linejoin:round}}
svg.gl{{vertical-align:middle;color:#1d2b6b}}
@media (prefers-color-scheme:dark){{svg.gl{{color:#9fb4ff}}}}
.crop{{display:inline-block;background-image:url(sheet.jpg);background-repeat:no-repeat;border:1px solid var(--line);border-radius:3px;margin:2px;vertical-align:middle}}
/* sheet viewer */
.viewer{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px}}
.vbar{{display:flex;flex-wrap:wrap;gap:14px;align-items:center;font-size:14px;margin:0 4px 8px}}
.vwrap{{position:relative;overflow:hidden;border-radius:6px}}
.vwrap img{{display:block;width:100%;height:auto}}
.vwrap svg{{position:absolute;left:0;top:0;width:100%;height:100%}}
.vwrap rect{{fill:transparent;stroke:#d62828;stroke-width:3;opacity:.0;cursor:pointer}}
.vwrap.boxes rect{{opacity:.75}}
.vwrap rect.slip{{stroke:#e09f00}}
.vwrap rect.hl{{opacity:1;fill:rgba(255,214,0,.35)}}
.vwrap text{{font:700 46px var(--mono);fill:#c1121f;paint-order:stroke;stroke:#fff;stroke-width:9px;pointer-events:none;display:none}}
.vwrap.letters text{{display:block}}
.vwrap text.slip{{fill:#b06d00}}
#tip{{position:fixed;pointer-events:none;background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:5px 9px;font-size:13px;box-shadow:0 2px 10px rgba(0,0,0,.15);display:none;z-index:10}}
/* section cards */
.cards{{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:12px}}
.card{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 12px}}
.ch{{margin-bottom:6px}} .sn{{font:700 13px var(--mono);color:var(--muted)}} .sw{{font-weight:700;letter-spacing:.04em}}
.ln{{display:flex;flex-wrap:wrap;gap:4px;margin:4px 0}}
.cell{{display:inline-flex;flex-direction:column;align-items:center;line-height:1.1}}
.cell b{{font:700 15px var(--mono);color:var(--accent)}}
.gs{{display:flex;flex-wrap:nowrap}}
.cell.slip b{{color:var(--warn)}}
.cell.slip .crop{{border-color:var(--warn);box-shadow:0 0 0 1px var(--warn)}}
.gap{{display:inline-flex;width:26px;height:38px;align-items:center;justify-content:center;border:1px dashed var(--warn);border-radius:3px;margin:2px;color:var(--warn)}}
/* tool */
.tool{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 16px}}
.tool textarea,.tool input{{width:100%;font:15px var(--mono);padding:8px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink)}}
.out{{min-height:60px;margin-top:8px;padding:8px;border:1px dashed var(--line);border-radius:6px;line-height:2.4;word-wrap:break-word}}
.out .sp{{display:inline-block;width:18px}}
.out .unk{{display:inline-block;font:700 16px var(--mono);color:var(--muted);border:1px dashed var(--muted);border-radius:3px;padding:0 3px;vertical-align:middle}}
.pal{{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}}
.pal button{{background:var(--soft);border:1px solid var(--line);border-radius:6px;padding:2px 6px;cursor:pointer;color:inherit}}
.pal button small{{display:block;font:11px var(--mono);color:var(--muted)}}
.pal button:hover{{background:var(--hl)}}
.decout{{font:700 20px var(--mono);letter-spacing:.08em;margin-top:8px;min-height:30px}}
.btnrow button{{margin-right:6px;margin-top:6px;font-size:13px;padding:3px 10px;border-radius:5px;border:1px solid var(--line);background:var(--soft);color:inherit;cursor:pointer}}
ul.notes li{{margin:6px 0}}
.cmp td:nth-child(2),.cmp td:nth-child(3){{font-family:var(--mono);font-weight:600}}
.bad{{color:var(--bad)}} .ok{{color:var(--good)}}
footer{{max-width:1100px;margin:50px auto 40px;padding:0 22px;color:var(--muted);font-size:13px}}
</style>
</head>
<body>
<header>
<h1>Norfolk “snap dragons” glyph cipher</h1>
<div class="sub">r/ciphers post <a href="https://www.reddit.com/r/ciphers/comments/1ij6tr7/hey_just_wondering_if_any_one_can_help_me_with/">1ij6tr7</a>,
“Hey just wondering if any one can help me with this cipher?” by u/MITchELL3800, 6 February 2025 (flair: Unsolved)</div>
<div class="status">Deciphered: a home-made one-glyph-per-letter alphabet. 11 of 12 sections read cleanly; the copy has 5 small slips</div>
<nav class="toc"><b>Contents</b>
<ol>
<li><a href="#answer">The decrypt</a></li>
<li><a href="#source">The post, the sheet and the people</a></li>
<li><a href="#viewer">Interactive sheet</a></li>
<li><a href="#sections">Section by section</a></li>
<li><a href="#key">The key (letter → glyph)</a></li>
<li><a href="#glyphs">Glyph inventory (glyph → letter)</a></li>
<li><a href="#slips">The five copying slips</a></li>
<li><a href="#how">How it was solved</a></li>
<li><a href="#spartan">Why not SPARTAN?</a></li>
<li><a href="#design">Structure of the alphabet</a></li>
<li><a href="#tool">Encoder / decoder</a></li>
<li><a href="#type">Cipher type and the generator collection</a></li>
<li><a href="#files">Files</a></li>
</ol></nav>
</header>
<main>

<section id="answer">
<h2>1. The decrypt</h2>
<p>Each section is a short phrase. In sheet order (left column top to bottom, then right column):</p>
<div class="answer">
MY LOVE FOR NORFOLK<span class="sep">·</span>WATCHING<span class="sep">·</span>A HYBRID<span class="sep">·</span>A CR<i>(A)</i>FT<span class="sep">·</span>HUE<span class="sep">·</span>KEEPER<br>
A FOWL<span class="sep">·</span>YOU<span class="sep">·</span>FOREVER<span class="sep">·</span>THE<span class="sep">·</span>GUARD<i>(I)</i>AN<span class="sep">·</span>IN FLIGHT
</div>
<p>Letters in <span style="color:var(--warn)">(brackets)</span> are missing from the copy. The OP says the sections
“aren't necessarily in order” and one is still missing. Read as a set, the phrases describe a creature that is
<i>a hybrid, a fowl, a craft in flight, watching you, the guardian, keeper forever</i>. That fits a dragon, which fits
the OP's hint “to do with snap dragons” (Snap is Norwich's civic dragon). One possible order:</p>
<div class="answer" style="font-size:17px">A HYBRID, A FOWL, A CRAFT IN FLIGHT,<br>WATCHING YOU, THE GUARDIAN, KEEPER FOREVER,<br>… HUE … MY LOVE FOR NORFOLK</div>
<p class="small muted">The order is a guess: the sections are loose, and HUE probably belongs with the missing section (a
colour?). The words themselves are not in doubt. All but one come out of the key with no choices left
(<a href="#how">§8</a>).</p>
<div class="cn">The OP's guesses NORFOLK, FOR, FOREVER and KEEPER are right. The commenter's SPARTAN is not: that line is
GUARD(I)AN, and SPARTAN's letters clash with five other sections (<a href="#spartan">§9</a>). The clashes the commenter
hit come from SPARTAN, not from a faulty puzzle. What is left are five small copying slips (<a href="#slips">§7</a>).</div>
</section>

<section id="source">
<h2>2. The post, the sheet and the people</h2>
<ul class="notes">
<li><b>Post:</b> <a href="https://www.reddit.com/r/ciphers/comments/1ij6tr7/hey_just_wondering_if_any_one_can_help_me_with/">reddit.com/r/ciphers/comments/1ij6tr7</a>,
by <b>u/MITchELL3800</b>, 6 Feb 2025 16:38 UTC. Text: “Each section is split up by a line, they arent necessarily in order. One section is still missing.
We think the 4th line is norfolk and bottom line is keeper. Any help will be massively appreciated! It's a norfolk based cipher, and to do with snap dragons!”
Image: <a href="https://i.redd.it/0dsqhqnarjhe1.jpeg">i.redd.it/0dsqhqnarjhe1.jpeg</a> (3000×4000, photographed sideways).</li>
<li><b>u/MITchELL3800</b> (OP), follow-up comment: “I should add, right hand column 4th down, we think is "forever"!”</li>
<li><b>u/candi_jay</b> (comment, 8 Feb 2025): tried it as a cryptogram; agreed with norfolk, for, forever and keeper,
suggested “spartan” for a later section, and found that the letters then clash. Asked whether the puzzle maker could
check the puzzle.</li>
<li>The glyphs are hand-drawn in blue pen on a print-out of a mock browser window (“MUSTARD”, http://www.justmustard.com),
probably scrap paper. Colman's Mustard is a Norwich firm, so the sheet may belong to the same Norwich theme. Each glyph sits
on its own little blank, and ruled lines divide the 12 sections: 6 in the left column, 6 in the right.</li>
<li>No source for the puzzle (trail, event or book) was found. Searches covered Norwich dragon trails (GoGoDragons 2015, the
Norwich Dragon Festival, Snap the dragon) and the mock site. The thread was read from the saved page and the PullPush archive.</li>
</ul>
</section>

<section id="viewer">
<h2>3. Interactive sheet</h2>
<div class="viewer">
<div class="vbar">
<label><input type="checkbox" id="cbBoxes" checked> glyph boxes</label>
<label><input type="checkbox" id="cbLetters" checked> decoded letters</label>
<span class="muted small">Hover a glyph for its reading. Click a row of the <a href="#key">key table</a> to light up every glyph of that letter. Orange marks a slip.</span>
</div>
<div class="vwrap boxes letters" id="vwrap"><img src="sheet.jpg" alt="The posted sheet, turned upright" width="2000" height="1500">
<svg id="vsvg" viewBox="0 0 2000 1500" preserveAspectRatio="none"></svg></div>
</div>
<div id="tip"></div>
<p class="small muted">The photo is turned 90° to stand upright and scaled to 2000×1500. Boxes come from an ink mask
(<code>work/seg.py</code>, <code>work/boxes.py</code>). A few faint strokes were placed by hand
(<code>work/make_transcription.py</code>).</p>
</section>

<section id="sections">
<h2>4. Section by section</h2>
<p class="muted small">Every glyph is cut from the photo, with its reading underneath. Orange = slip; ∅ = a letter missing from the copy; · = the glyph the OP crossed out.
M and W are each written as two separate strokes, with the OP putting a blank under each stroke.</p>
<div class="cards">
{section_cards()}
</div>
</section>

<section id="key">
<h2>5. The key (letter → glyph)</h2>
<p class="muted small">{n_glyph} glyph slots on the sheet = {n_letters} letters. The extras are the two-stroke M and W (3 letters in 6 slots), the crossed-out glyph, and two missing letters counted in.
J, Q, S, X and Z never occur. B occurs once, but in L's glyph. Copyable list: <code>key.json</code>.</p>
<table id="keytab"><thead><tr><th>Letter</th><th>Glyph (redrawn)</th><th>Every occurrence on the sheet</th><th class="n">n</th><th>Seen in / notes</th></tr></thead>
<tbody>
{key_rows()}
</tbody></table>
</section>

<section id="glyphs">
<h2>6. Glyph inventory (glyph → letter)</h2>
<p class="muted small">The transcription tokens used in <code>transcription.json</code>, most frequent first, with every crop.</p>
<table><thead><tr><th>Token</th><th>Glyph</th><th>Shape</th><th class="n">n</th><th>Occurrences</th><th>Reads</th></tr></thead>
<tbody>
{glyph_rows()}
</tbody></table>
</section>

<section id="slips">
<h2>7. The five copying slips</h2>
<table><thead><tr><th>Section</th><th>Word</th><th>What is wrong</th></tr></thead><tbody>
{slip_rows()}
</tbody></table>
<p>None of the slips changes the word: in each case only one English word fits the rest of the letters. Two are a stroke
added or dropped between look-alike 7s (C and L differ only by the crossbar). Two are a letter left out. The fifth is the
OP's own crossing-out. All this suggests a hand copy made in a hurry, from a source we haven't seen (the
sections may have been found in different places). It does not suggest a broken cipher.</p>
</section>

<section id="how">
<h2>8. How it was solved</h2>
<ol>
<li><b>Transcription.</b> 82 glyph slots in 23 shapes (§6). Several shapes recur often (∟ ×7, ɾ ×7, × ×8, [ ×6), which looks
like a simple substitution. Three sections start with a lone “[”, a one-letter word: A or I.</li>
<li><b>The OP's anchors.</b> NORFOLK (<code>F ɾ × ✓ ɾ 7 ]</code>, with the two O's matching) and FOR above it agree with FOREVER
(<code>√ ɾ × ∟ ✶ ∟ ×</code>, R and E repeated) and KEEPER (<code>] ∟ ∟ E ✗ V ×</code>). Together they give N O R F L K E V. ✓ and √ are both F,
which is the same tick drawn slanted or upright.</li>
<li><b>Strict substitution fails.</b> Even after pinning these words, no one-glyph-one-letter key makes every line English
(<code>work/patsolve.py</code>). Most of the trouble comes from SPARTAN.</li>
<li><b>Annealing with slips allowed.</b> <code>work/anneal.py</code> searches keys and scores each line by the best dictionary word,
with a penalty for each mismatched glyph. Every run settled on IN FLIGHT and THE for the right column. Neither uses SPARTAN's
letters: ᛦ comes out as G, not S, and ᛉ comes out as T.</li>
<li><b>The pattern that settles it.</b> The three stem runes then read G = ᛦ (two legs down), H = an X missing its upper-left arm,
I = a full X. Their letters 13 places on, T U V, are the same three glyphs turned upside down: T = ᛉ, U = ᛉ plus a leg, V = an X
at the top of the stem. Such a pattern is a sign of a designed alphabet, not of chance (§10).</li>
<li><b>Everything else is forced.</b> With G H I T U V fixed, the rest of the key follows. Each word below is decoded
with key letters taken from other sections, so the section itself is a check:
<ul>
<li>HUE (H from THE/FLIGHT, U from YOU/GUARDIAN), YOU (Y from HYBRID/MY), THE (T from FLIGHT/WATCHING)</li>
<li>IN FLIGHT: every letter is pinned by other sections</li>
<li>“? A T C H I N G”: only WATCHING, with the split-Λ W that also gives A FOWL</li>
<li>A HY?RID: only HYBRID (slip at B); A CR?FT: CRAFT (letter missing); GUAR D ? A N: GUARDIAN (letter missing)</li>
<li>“\\ / //” + ?OVE FOR NORFOLK: MY LOVE FOR NORFOLK</li>
</ul></li>
</ol>
</section>

<section id="spartan">
<h2>9. Why not SPARTAN?</h2>
<p>The commenter's reading of the right column's fifth section, <code>ᛦ ᛉ⟍ [ × | [ F</code> = S P A R T A N, fits that one line perfectly:
the two A's match, and R and N agree with NORFOLK. But it puts S, P and T on glyphs that the other sections need for other letters:</p>
<table class="cmp"><thead><tr><th>Glyph</th><th>SPARTAN says</th><th>Rest of sheet says</th><th>Evidence</th></tr></thead><tbody>
<tr><td>{svg(GLYPH['LA'][1],22)} ᛦ</td><td class="bad">S</td><td class="ok">G</td><td>IN FLIGHT, WATCHING</td></tr>
<tr><td>{svg(GLYPH['YK'][1],22)} ᛉ + leg</td><td class="bad">P</td><td class="ok">U</td><td>YOU, HUE (and KEEPER already has a different glyph for P)</td></tr>
<tr><td>{svg(GLYPH['I'][1],22)} |</td><td class="bad">T</td><td class="ok">D</td><td>HYBRID; T is ᛉ in THE, FLIGHT, WATCHING, CR(A)FT</td></tr>
</tbody></table>
<p>With G-U-A-R-D-A-N the line is GUARDIAN with the I left out, a slip of the same kind as CR(A)FT. It also fits the theme
(guardian, keeper, watching), where SPARTAN fits nothing else on the sheet.</p>
</section>

<section id="design">
<h2>10. Structure of the alphabet</h2>
<ul class="notes">
<li><b>Upside-down pairs, 13 apart.</b> {svg(GLYPH['LA'][1],22)}G ↔ {svg(GLYPH['Y'][1],22)}T,
{svg(GLYPH['K'][1],22)}H ↔ {svg(GLYPH['YK'][1],22)}U, {svg(GLYPH['XM'][1],22)}I ↔ {svg(GLYPH['XT'][1],22)}V.
Within each triple the strokes build up: two arms, then three, then four. The second triple is the first one turned upside
down (the X just moves to the top of the stem).</li>
<li><b>M and W</b> are a V and a Λ, each written as two separate strokes ({svg(SVG_M,22)} {svg(SVG_W,22)}). They mirror the Latin M/W pair,
which are each other upside down, and they look like the middle strokes of the letters.</li>
<li><b>Mirror pair E/F:</b> {svg(GLYPH['LD'][1],22)} E (stem left, foot right) and {svg(GLYPH['J'][1],22)} F (stem right, hook left).</li>
<li><b>Bar variants:</b> C {svg(GLYPH['G7'][1],22)} / L {svg(GLYPH['L7'][1],22)}, O {svg(GLYPH['HK'][1],22)} / N {svg(GLYPH['FF'][1],22)},
A {svg(GLYPH['LB'][1],22)} / P {svg(GLYPH['EE'][1],22)} each differ by one middle bar. The letter gaps (+9, −1, +15) follow no rule, so
these are probably just reused shapes.</li>
<li>Several glyphs look like Pigpen cells ([, ], 7, ɾ, ∟, √), and others like runes (ᛉ, ᛦ, ᚼ). Neither works as a key:
standard Pigpen, Elder/Younger Futhark, Anglo-Saxon futhorc, Skyrim's Dovahzul and D&amp;D's Iokharic dragon script were all
compared. The alphabet looks home-made, built from those parts.</li>
</ul>
</section>

<section id="tool">
<h2>11. Encoder / decoder</h2>
<div class="tool">
<h3 style="margin-top:0">Encode</h3>
<input id="encIn" value="My love for Norfolk" aria-label="text to encode">
<div class="out" id="encOut"></div>
<p class="small muted">Uses the redrawn glyphs from §5. Letters never seen on the sheet (B J Q S X Z) show as a dashed box.</p>
<h3>Decode (click glyphs)</h3>
<div class="pal" id="pal"></div>
<div class="btnrow"><button id="bSpace">space</button><button id="bBack">⌫ back</button><button id="bClear">clear</button>
<button id="bDemo">load the whole sheet</button></div>
<div class="out" id="decGl"></div>
<div class="decout" id="decOut"></div>
</div>
</section>

<section id="type">
<h2>12. Cipher type and the generator collection</h2>
<p>Type: a <b>home-made symbol alphabet</b>, one hand-drawn glyph per letter (simple monoalphabetic substitution), word
breaks kept, with a couple of drawing variants (E as ∟ or V, F as √ or ✓). The cipher-generator collection
(<code>~/projects/github/kryptos/ciphers/cipher-generator</code>) already covers this as
<b>“Symbol Alphabet (glyph tokens)”</b> (<code>coll_symbol_alphabet</code>), and as “Symbol Alphabet, Two Variants per Letter” for the variants.
Nothing new was added. The collection's type survey (<a href="../collection-cipher-types/index.html">collection-cipher-types</a>) lists this entry
under <i>symbol-alphabet</i> and <i>simple-substitution</i>.</p>
</section>

<section id="files">
<h2>13. Files</h2>
<ul class="notes">
<li><code>sheet.jpg</code>: the posted photo, turned upright, 2000×1500</li>
<li><code>transcription.json</code>: all 82 glyph slots, with section, line, token and box</li>
<li><code>key.json</code>: letter → glyph tokens, plus a description and redrawn SVG path for each token</li>
<li><code>decrypt.txt</code>: one line per section</li>
<li><code>build_report.py</code>: builds this page, <code>key.json</code> and <code>decrypt.txt</code> (with self-checks of key against reading)</li>
<li><code>work/seg.py</code>, <code>work/boxes.py</code>: ink mask and glyph boxes. <code>work/make_transcription.py</code>: final boxes.
<code>work/lines.py</code>: token transcription by line. <code>work/patsolve.py</code>, <code>work/patsolve_h.py</code>: dictionary pattern search
(strict / homophones allowed). <code>work/anneal.py</code>: key search tolerating slips.</li>
</ul>
</section>
</main>
<footer>Decipherment and report: Claude (Anthropic), for doranchak's misc-crypto-mysteries collection, December 2026.
The puzzle is u/MITchELL3800's post; the anchor words NORFOLK, FOR, FOREVER and KEEPER are the OP's and u/candi_jay's.</footer>

<script>
const G = {json.dumps(VIZ)};
const ENC = {json.dumps(ENC)};
const PAL = {json.dumps(PALETTE)};
const SHEET = {json.dumps([[sec, [w for ln, (w, c) in lines]] for sec, lines in SECTIONS])};
const NS = "http://www.w3.org/2000/svg";
const vs = document.getElementById("vsvg"), tip = document.getElementById("tip"), vw = document.getElementById("vwrap");
const byLetter = {{}};
G.forEach(g => {{
  const [x, y, w, h] = g.b;
  const r = document.createElementNS(NS, "rect");
  r.setAttribute("x", x - 3); r.setAttribute("y", y - 3); r.setAttribute("width", w + 6); r.setAttribute("height", h + 6);
  if (g.x) r.classList.add("slip");
  r.addEventListener("mousemove", e => {{
    tip.style.display = "block"; tip.style.left = (e.clientX + 14) + "px"; tip.style.top = (e.clientY + 12) + "px";
    tip.innerHTML = `<b>${{g.l === "-" ? "crossed out" : g.l}}</b> in <b>${{g.w}}</b><br><span style="color:var(--muted)">glyph ${{g.i}} · ${{g.s}} · token ${{g.t}}</span>`;
  }});
  r.addEventListener("mouseleave", () => tip.style.display = "none");
  vs.appendChild(r);
  (byLetter[g.l] = byLetter[g.l] || []).push(r);
  if ([2, 19, 53].includes(g.i)) return;   // two-stroke M / W: one label per pair
  let lx = x + w / 2;
  if ([1, 18, 52].includes(g.i)) {{ const n = G[g.i].b; lx = (x + n[0] + n[2]) / 2; }}
  const t = document.createElementNS(NS, "text");
  t.setAttribute("x", lx);
  t.setAttribute("y", y - 8); t.setAttribute("text-anchor", "middle");
  if (g.x) t.classList.add("slip");
  t.textContent = g.l === "-" ? "·" : g.l;
  vs.appendChild(t);
}});
document.getElementById("cbBoxes").onchange = e => vw.classList.toggle("boxes", e.target.checked);
document.getElementById("cbLetters").onchange = e => vw.classList.toggle("letters", e.target.checked);
document.querySelectorAll("#keytab tr[data-l]").forEach(tr => tr.addEventListener("click", () => {{
  const on = !tr.classList.contains("on");
  document.querySelectorAll("#keytab tr.on").forEach(x => x.classList.remove("on"));
  document.querySelectorAll("#vsvg rect.hl").forEach(x => x.classList.remove("hl"));
  if (on) {{
    tr.classList.add("on");
    (byLetter[tr.dataset.l] || []).forEach(r => r.classList.add("hl"));
    document.getElementById("viewer").scrollIntoView({{behavior: "smooth"}});
  }}
}}));
function glyphSVG(path, size) {{
  return `<svg class="gl" viewBox="0 0 40 60" width="${{size}}" height="${{size * 1.5}}"><path d="${{path}}"/></svg>`;
}}
function encode() {{
  const s = document.getElementById("encIn").value.toUpperCase();
  let h = "";
  for (const ch of s) {{
    if (ENC[ch]) h += glyphSVG(ENC[ch], 26);
    else if (/[A-Z]/.test(ch)) h += `<span class="unk">${{ch}}</span>`;
    else if (ch === " ") h += '<span class="sp"></span>';
    else if (ch === "\\n") h += "<br>";
  }}
  document.getElementById("encOut").innerHTML = h;
}}
document.getElementById("encIn").addEventListener("input", encode); encode();
let typed = [];
function renderDec() {{
  document.getElementById("decGl").innerHTML = typed.map(c => c === " " ? '<span class="sp"></span>' : glyphSVG(ENC[c], 22)).join("");
  document.getElementById("decOut").textContent = typed.join("");
}}
const pal = document.getElementById("pal");
PAL.forEach(([L, p]) => {{
  const b = document.createElement("button");
  b.innerHTML = glyphSVG(p, 22) + `<small>${{L}}</small>`;
  b.title = "glyph for " + L;
  b.onclick = () => {{ typed.push(L); renderDec(); }};
  pal.appendChild(b);
}});
document.getElementById("bSpace").onclick = () => {{ typed.push(" "); renderDec(); }};
document.getElementById("bBack").onclick = () => {{ typed.pop(); renderDec(); }};
document.getElementById("bClear").onclick = () => {{ typed = []; renderDec(); }};
document.getElementById("bDemo").onclick = () => {{
  typed = [];
  SHEET.forEach(([s, ws], k) => {{ ws.forEach(w => {{ for (const c of w.replace(/[()]/g, "")) typed.push(c); typed.push(" "); }}); }});
  renderDec();
}};
</script>
</body>
</html>
"""
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(page)
print("wrote index.html,", n_glyph, "glyphs,", n_letters, "letters")
