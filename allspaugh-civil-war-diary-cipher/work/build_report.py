#!/usr/bin/env python3
"""Build index.html, results/key.txt, results/plaintext.txt and
results/transcription.txt from results/passages.json + results/boxes.json."""
import html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P = json.load(open(os.path.join(ROOT, "results/passages.json")))
B = json.load(open(os.path.join(ROOT, "results/boxes.json")))
passages = P["passages"]
esc = html.escape

# ---------------------------------------------------------------- the key
# SVG strokes in a 40x44 box. dots = filled points. src: who identified it.
KEY = {
 "A": dict(d="M12 16V34H33", sign="∟", src="Ren", desc="right angle, upright on the left"),
 "B": dict(d="M11 9L31 35", sign="\\", src="Ren", desc="back-slash"),
 "C": dict(d="M8 18H32", dots=[(20, 29)], sign="⨪", src="Ren", desc="bar with a dot below"),
 "D": dict(d="M31 9L11 35", sign="/", src="Ren", desc="slash"),
 "E": dict(d="M11 11L31 33M31 11L11 33", sign="×", src="Ren", desc="cross: B and D on top of each other"),
 "F": dict(d="M30 9L13 35M14 7L16 15", sign="'/", src="Ren", desc="slash with a tick: D + tick"),
 "G": dict(d="M26 9L14 34H33", sign="∠", src="Ren", desc="angle"),
 "H": dict(d="M8 17H32M8 27H32", sign="=", src="Ren", desc="two bars"),
 "I": dict(d="M8 27H32", dots=[(20, 17)], sign="∸", src="Ren", desc="bar with a dot above"),
 "J": dict(d="", sign="", src="", desc="not seen"),
 "K": dict(d="M31 9L12 22L31 35M17 29L12 37", sign="ꝁ", src="new", desc="< with a stroke (THINK, BREAK, KNOW)"),
 "L": dict(d="M13 35V9H31", sign="Γ", src="Ren", desc="gamma"),
 "M": dict(d="M8 13H32M8 22H32M8 31H32", sign="≡", src="Ren", desc="three bars"),
 "N": dict(d="M17 9L9 35M30 9L22 35", sign="//", src="Ren", desc="two slashes"),
 "O": dict(d="M8 22H32", dots=[(20, 12), (20, 32)], sign="÷", src="Ren", desc="division sign: C and I together"),
 "P": dict(d="M11 9L31 35M27 7L24 15", sign="\\'", src="new", desc="back-slash with a tick: B + tick (PLAYED, PROMISED, RAPE)"),
 "Q": dict(d="M14 8V35M14 24C19 18 30 19 30 28C30 35 21 38 14 34", sign="b", src="Ren", desc="b"),
 "R": dict(d="M11 11H30L11 33H30", sign="z", src="Ren", desc="z"),
 "S": dict(d="M16 9V35M25 9V35", sign="∥", src="Ren", desc="two uprights"),
 "T": dict(d="M11 11H30L18 35", sign="7", src="Ren", desc="7 (the diarist mostly writes an I-beam ⌶)"),
 "U": dict(d="M10 10V29H30V10M20 10V29M8 35H32", sign="ɯ̲", src="Ren", desc="ш underlined"),
 "V": dict(d="M10 35L20 9L30 35", sign="∧", src="Ren", desc="caret"),
 "W": dict(d="M12 8V34M12 8H19C26 8 26 20 19 20H12M19 20C27 20 27 34 19 34H12M7 27H32", sign="ʙ", src="Ren", desc="B with a cross-bar"),
 "X": dict(d="M20 9V35M8 22H32", sign="+", src="new", desc="+ or ~ (ANXIOUS, NEXT); tentative"),
 "Y": dict(d="M27 9C21 7 20 12 20 18V30C20 38 13 38 11 34", sign="∫", src="Ren", desc="integral sign"),
 "Z": dict(d="", sign="", src="", desc="not seen"),
}
EXAMPLES = {  # passage that shows the letter well
 "A": "P05b", "B": "P05b", "C": "P05b", "D": "P05b", "E": "P05b", "F": "P05b", "G": "P05a", "H": "P05b",
 "I": "P05b", "K": "P10", "L": "P05b", "M": "P05a", "N": "P05b", "O": "P05b", "P": "P12", "Q": "P12",
 "R": "P05a", "S": "P05b", "T": "P05b", "U": "P05b", "V": "P05b", "W": "P05a", "X": "P12", "Y": "P05a",
}


def svg(letter, size=30, cls="g"):
    k = KEY.get(letter)
    if not k or not k["d"]:
        return f'<span class="gx">{esc(letter)}</span>'
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="2.6"/>' for x, y in k.get("dots", []))
    return (f'<svg class="{cls}" width="{size}" height="{round(size*1.1)}" viewBox="0 0 40 44">'
            f'<path d="{k["d"]}"/>{dots}</svg>')


# ---------------------------------------------------------------- results/*.txt
CONF = {"solid": "read in full", "most": "mostly read", "part": "fragments", "none": "not read"}
with open(os.path.join(ROOT, "results/key.txt"), "w") as f:
    f.write("Harrison Allspaugh diary cipher (1864-65): letter -> sign\n"
            "Ren = Qingchun Ren, Feb 2012 (diarycodebreak blog); new = added in this report\n\n")
    for L, k in KEY.items():
        f.write(f"{L}  {k['sign'] or '-':4} {k['src'] or '-':4} {k['desc']}\n")
    f.write("\nConventions: comma = word divider, period = sentence end; a sign drawn inside a loop\n"
            "(circled) is a capital; underlined words are names; random decoy strokes (extra slashes,\n"
            "bars, uprights) are laid over many signs and must be ignored.\n")
with open(os.path.join(ROOT, "results/plaintext.txt"), "w") as f:
    for p in passages:
        f.write(f"{p['id']:5} {p['date']:16} [{CONF[p['conf']]}]  {p['reading'] or '(not read)'}\n")
with open(os.path.join(ROOT, "results/transcription.txt"), "w") as f:
    f.write(P["legend"]["glyphs"] + "\n" + P["legend"]["reading"] + "\n\n")
    for p in passages:
        f.write(f"== {p['id']}  scan page {p['page']}  {p['date']}"
                + (f"  (DIY History {p['diy']})" if p.get("diy") else "") + "\n")
        if p.get("before"):
            f.write(f"   after: {p['before']}\n")
        for g in p.get("glyphs", []):
            f.write(f"   {g}\n")
        f.write(f"   -> {p['reading'] or '(not read)'}   [{CONF[p['conf']]}]\n\n")

# ---------------------------------------------------------------- html pieces
def key_rows():
    out = []
    for L, k in KEY.items():
        if not k["d"]:
            out.append(f'<tr class="unseen"><td class="L">{L}</td><td class="gl">–</td><td>–</td><td>{k["desc"]}</td><td></td></tr>')
            continue
        src = ('<span class="chip ren">Ren 2012</span>' if k["src"] == "Ren"
               else '<span class="chip new">new here</span>')
        ex = EXAMPLES.get(L, "")
        out.append(f'<tr><td class="L">{L}</td><td class="gl">{svg(L, 34)}</td>'
                   f'<td class="mono">{esc(k["sign"])}</td><td>{esc(k["desc"])}</td>'
                   f'<td>{src} <a href="#{ex}" class="small">{ex}</a></td></tr>')
    return "\n".join(out)


def clean_line(text):
    """Re-encode a reading with clean (decoy-free) signs."""
    parts = []
    for i, ch in enumerate(text):
        nxt = text[i + 1] if i + 1 < len(text) else " "
        prv = text[i - 1] if i else " "
        if ch.isalpha() and ch.upper() in KEY:
            parts.append(svg(ch.upper(), 18, "g sm"))
        elif ch == " ":
            if prv not in ".? ":
                parts.append('<span class="cm">,</span>')
        elif ch == "." or (ch == "?" and prv.isalpha() and nxt == " "):
            parts.append('<span class="cm">.</span> ')
        elif ch == "?":
            parts.append('<span class="gx">?</span>')
        elif ch == "—":
            parts.append('<span class="gx">…</span>')
    return "".join(parts)


def fmt_reading(r):
    if not r:
        return '<span class="muted">not read</span>'
    s = esc(r)
    import re
    s = re.sub(r"~(.*?)~", r'<s class="muted">\1</s>', s)
    s = re.sub(r"\[([^\]]*)\]", r'<span class="unc">[\1]</span>', s)
    return s


def card(p):
    crops = "".join(f'<img loading="lazy" src="img/passages/{c}.jpg" alt="scan of {p["id"]}" data-crop="{c}">'
                    for c in p["crops"])
    glyphs = ""
    if p.get("glyphs"):
        glyphs = ('<div class="lbl">signs as written</div><pre class="gl">'
                  + esc(" | ".join(p["glyphs"])) + "</pre>")
    reenc = ""
    rd = p["reading"]
    if p["conf"] in ("solid", "most") and rd:
        import re
        plain = re.sub(r"~.*?~|\[[^\]]*\]|[^A-Z .?—']", lambda m: "—" if m.group(0).startswith(("[", "~")) else m.group(0), rd)
        reenc = f'<div class="lbl">the reading, re-enciphered without decoys</div><div class="reenc">{clean_line(plain)}</div>'
    meta = [f'scan page {p["page"]}']
    if p.get("where"):
        meta.append(esc(p["where"]))
    if p.get("diy"):
        it, pg = p["diy"].split("/")
        meta.append(f'<a href="https://web.archive.org/web/2016/http://diyhistory.lib.uiowa.edu/transcribe/{it}/{pg}">DIY History {esc(p["diy"])}</a>')
    before = f'<div class="before">after: “{esc(p["before"])}”</div>' if p.get("before") else ""
    note = f'<div class="pnote">{esc(p["note"])}</div>' if p.get("note") else ""
    return f'''<article class="card c-{p["conf"]}" id="{p["id"]}">
<header><b>{p["id"]}</b> <span class="date">{esc(p["date"])}</span> <span class="chip {p["conf"]}">{CONF[p["conf"]]}</span>
<button class="show" data-id="{p["id"]}">show on page</button></header>
<div class="meta small muted">{" · ".join(meta)}</div>{before}
<div class="crops">{crops}</div>
{glyphs}
<div class="lbl">reading</div><div class="reading">{fmt_reading(rd)}</div>
{reenc}{note}
</article>'''


def diary_prose():
    out = []
    for p in passages:
        if not p["reading"]:
            continue
        out.append(f'<p><a href="#{p["id"]}" class="pd">{esc(p["date"])}</a> '
                   f'{fmt_reading(p["reading"])}'
                   f' <span class="chip {p["conf"]} tiny">{CONF[p["conf"]]}</span></p>')
    return "\n".join(out)


counts = {c: sum(p["conf"] == c for p in passages) for c in CONF}
crop_to_pid = {c: p["id"] for p in passages for c in p["crops"]}
viewer_boxes = [dict(b, crop=f'p{b["page"]:02d}_{b["k"]:02d}',
                     pid=crop_to_pid.get(f'p{b["page"]:02d}_{b["k"]:02d}', "")) for b in B["boxes"]]
JS_DATA = json.dumps(dict(
    key={L: dict(d=k["d"], dots=k.get("dots", []), sign=k["sign"]) for L, k in KEY.items()},
    boxes=viewer_boxes, pw=B["page_w"], ph=B["page_h"],
    passages={p["id"]: dict(reading=p["reading"], conf=p["conf"], date=p["date"], page=p["page"]) for p in passages},
), ensure_ascii=False)

pages_opts = "".join(f'<option value="{i}">page {i}</option>' for i in range(1, 24))

HTML = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Harrison Allspaugh’s coded Civil War diary (1864–65): the cipher, solved and transcribed</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
  --accent:#2f6b55;--blue:#2a6f97;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;--bad:#b42318;--bad-soft:#fde4e1;
  --mid:#2a6f97;--mid-soft:#e0edf5;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace;--glyph:#3b2f2a}}
@media (prefers-color-scheme:dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;
  --soft:#22272c;--accent:#7cc4a6;--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018;--bad:#f0857a;--bad-soft:#3a1f1c;
  --mid:#6db3dc;--mid-soft:#1a2b36;--glyph:#e9dccd}}
  .crops img,#viewer img{{filter:invert(.88) hue-rotate(180deg)}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header.top,main{{max-width:1180px;margin:0 auto;padding:0 22px}}
header.top{{padding-top:28px}}
h1{{font-size:27px;margin:0 0 4px;letter-spacing:-.01em}}
h2{{font-size:21px;margin:0 0 8px}} h3{{font-size:16px;margin:18px 0 6px}}
section{{margin-top:40px}}
a{{color:var(--blue)}}
.sub{{color:var(--muted);font-size:14px}}
nav.toc{{margin-top:14px;font-size:13.5px;color:var(--muted)}} nav.toc a{{margin-right:10px}}
.status{{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}}
.muted{{color:var(--muted)}} .small{{font-size:13px}} .mono{{font-family:var(--mono)}}
code{{font-family:var(--mono);background:var(--soft);padding:1px 5px;border-radius:4px;font-size:13px}}
pre{{font-family:var(--mono);font-size:13px;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 12px;overflow:auto;line-height:1.45;white-space:pre-wrap}}
.note{{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px;margin:12px 0}}
.ok{{background:var(--good-soft);border-left:4px solid var(--good);padding:8px 12px;border-radius:4px;font-size:14px;margin:12px 0}}
table.t{{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);font-size:14px}}
table.t th,table.t td{{padding:5px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}}
table.t th{{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}}
td.L{{font:700 18px var(--mono);width:34px;text-align:center}} td.gl{{text-align:center;width:60px}}
tr.unseen td{{color:var(--muted)}}
svg.g{{stroke:var(--glyph);stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round;fill:none;vertical-align:middle}}
svg.g circle{{fill:var(--glyph);stroke:none}} svg.g .dec{{stroke:#b42318;opacity:.75}} svg.g ellipse{{stroke-width:1.8}}
.gx{{display:inline-block;border:1px dashed var(--muted);border-radius:3px;padding:0 3px;font:12px var(--mono);color:var(--muted);vertical-align:middle}}
.cm{{font:700 16px Georgia,serif;color:var(--muted);margin:0 1px;vertical-align:bottom}}
.chip{{display:inline-block;font-size:11.5px;font-weight:600;border-radius:10px;padding:1px 8px;border:1px solid}}
.chip.solid,.chip.ren{{color:var(--good);background:var(--good-soft);border-color:var(--good)}}
.chip.most,.chip.new{{color:var(--mid);background:var(--mid-soft);border-color:var(--mid)}}
.chip.part{{color:var(--warn);background:var(--warn-soft);border-color:var(--warn)}}
.chip.none{{color:var(--bad);background:var(--bad-soft);border-color:var(--bad)}}
.chip.tiny{{font-size:10px;padding:0 5px;font-weight:500}}
.cards{{display:grid;grid-template-columns:repeat(auto-fill,minmax(520px,1fr));gap:14px}}
@media (max-width:640px){{.cards{{grid-template-columns:1fr}}}}
.card{{background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--line);border-radius:8px;padding:10px 14px;scroll-margin-top:12px}}
.card.c-solid{{border-left-color:var(--good)}} .card.c-most{{border-left-color:var(--mid)}} .card.c-part{{border-left-color:var(--warn)}} .card.c-none{{border-left-color:var(--bad)}}
.card.flash{{outline:3px solid #d4a017}}
.card header{{display:flex;gap:8px;align-items:center;flex-wrap:wrap}} .card .date{{color:var(--muted)}}
.card header .show{{margin-left:auto}}
.crops img{{display:block;max-width:100%;margin:6px 0;border:1px solid var(--line);border-radius:4px;background:#fff}}
.before{{font:italic 14px Georgia,serif;color:var(--muted);margin-top:4px}}
.lbl{{font-size:11px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted);margin-top:8px}}
pre.gl{{margin:2px 0;padding:6px 9px;font-size:14px}}
.reading{{font:600 15.5px/1.5 Georgia,serif;letter-spacing:.02em}}
.unc{{color:var(--warn)}}
.reenc{{line-height:1.9}}
.pnote{{font-size:13.5px;color:var(--muted);margin-top:6px}}
.prose{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 20px;font:16px/1.6 Georgia,serif}}
.prose p{{margin:6px 0}} .prose a.pd{{font:600 13px -apple-system,sans-serif;text-decoration:none;margin-right:6px}}
button{{font:inherit;font-size:13px;padding:4px 10px;border-radius:6px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}}
button:hover{{border-color:var(--accent)}}
select,textarea,input[type=text]{{font:14px var(--mono);background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:6px}}
textarea{{width:100%;min-height:64px}}
#viewer{{position:relative;border:1px solid var(--line);border-radius:8px;overflow:auto;max-height:84vh;background:#ddd;margin-top:8px}}
#viewer .inner{{position:relative;width:100%}}
#viewer img{{display:block;width:100%}}
#viewer svg.ov{{position:absolute;left:0;top:0;width:100%;height:100%}}
.bx{{fill:rgba(255,210,0,.10);stroke-width:7;cursor:pointer}}
.bx.solid{{stroke:#2f7d4f}} .bx.most{{stroke:#2a6f97}} .bx.part{{stroke:#a16207}} .bx.none{{stroke:#b42318}}
.bx:hover,.bx.hl{{fill:rgba(255,210,0,.35);stroke:#d4a017;stroke-width:10}}
#vinfo{{min-height:2.6em;margin-top:6px;font:15px Georgia,serif}}
.kbd{{display:flex;flex-wrap:wrap;gap:4px;margin:8px 0}}
.kbd button{{padding:2px 4px;display:flex;flex-direction:column;align-items:center;min-width:38px}}
.kbd button span{{font:11px var(--mono);color:var(--muted)}}
#encOut{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px;min-height:60px;line-height:2.1}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:18px}} @media (max-width:860px){{.two{{grid-template-columns:1fr}}}}
.stat{{display:flex;gap:10px;flex-wrap:wrap;margin:10px 0}}
.stat div{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:8px 14px;text-align:center}}
.stat b{{display:block;font-size:22px}}
ul.tight li{{margin:3px 0}}
footer{{max-width:1180px;margin:50px auto 30px;padding:0 22px;color:var(--muted);font-size:13px}}
</style>
</head>
<body>
<header class="top">
<h1>Harrison Allspaugh’s coded Civil War diary (1864–65)</h1>
<div class="sub">The “Diary Code Break” puzzle (UC Berkeley, February 2012). Ohio veteran volunteer, 31st O.V.V.I., XIV Corps: the scanned pages, every highlighted code passage, the key, a page viewer and an encoder/decoder.</div>
<div class="status">Solved: one-to-one symbol alphabet with decoy strokes. {counts["solid"]+counts["most"]} of {len(passages)} passages read in full or nearly; {counts["part"]} in fragments; {counts["none"]} not read.</div>
<nav class="toc"><a href="#short">In short</a><a href="#who">Whose diary</a><a href="#key">Key</a><a href="#rules">Rules &amp; decoys</a><a href="#diary">The secret diary</a><a href="#viewer-sec">Page viewer</a><a href="#passages">All passages</a><a href="#tool">Encoder/decoder</a><a href="#new">What is new</a><a href="#open">Open questions</a><a href="#files">Sources &amp; files</a></nav>
</header>
<main>

<section id="short"><h2>In short</h2>
<ul class="tight">
<li>Inside an otherwise plain English diary, a Union soldier wrote his private remarks in a home-made symbol alphabet. They are about his health (“my old disease”), and about Augusta, Ann, Em, Mary and Sally. Each letter has one sign: <span class="mono">∟ \ ⨪ / × '/ ∠ = ∸ …</span>. A comma ends each word and a period ends each sentence.</li>
<li>To make it look harder, he laid <b>random extra strokes</b> over many signs, so that \ or / becomes ×, // becomes #, and ≡ becomes ∃. He also drew <b>capitals inside a loop</b> and <b>underlined names</b>. In February 2012 Qingchun Ren worked out 21 letters from the “house of ill fame” sentence. This report adds K, P and X, the conventions above, and a reading of all {len(passages)} highlighted passages in the compiled scan.</li>
<li>The diarist was <b>Jacob Harrison Allspaugh</b> (“H. Allspaugh”), Co. H, 31st Ohio Veteran Volunteer Infantry, of Mount Vernon, Ohio. The original volumes are in the University of Iowa Special Collections (MsC0008). Their English text, transcribed by volunteers on DIY History, matches the scans word for word, and the volunteers marked the coded bits “[cipher]” or “[Line of code]”.</li>
</ul>
<div class="stat"><div><b>{len(passages)}</b>passages</div><div><b>{counts["solid"]}</b>read in full</div><div><b>{counts["most"]}</b>mostly read</div><div><b>{counts["part"]}</b>fragments</div><div><b>{counts["none"]}</b>not read</div><div><b>24</b>letters known (no J, Z)</div></div>
</section>

<section id="who"><h2>Whose diary</h2>
<p>On 2 February 2012 a Berkeley history PhD student, Alison Weiss, posted photographs of the coded passages on the blog <a href="https://diarycodebreak.wordpress.com/">Diary Code Break</a>. Her department had obtained a copy of the diary. Over the next two weeks Qingchun Ren of the Berkeley mathematics department sent in the “Rosetta Stone” key, and a commenter (“Larry – IEOR Tools”) decoded the posted images with it. On 15 February the blog linked a PDF of 23 photocopied pages, the <i>Diary Scans – Compiled.pdf</i> used here, with every code passage marked in yellow highlighter. The promised full transcription never appeared, and <a href="https://ergodicity.net/2012/02/17/civil-war-diary-code/">ergodicity.net</a> (17 Feb 2012) is the only other write-up.</p>
<p>The blog never named the soldier. The English entries settle it: the furlough at Hebron and Mount Vernon, Camp Dennison, Ringgold, Marietta, Atlanta, Savannah, the Carolinas, Baird’s division and the 82nd Indiana. They match, line for line, the diaries of <b>Jacob Harrison Allspaugh</b>, Co. H, <b>31st Ohio Veteran Volunteer Infantry</b>, 3rd Brigade, 3rd Division, XIV Corps. Those diaries are held as <a href="https://aspace.lib.uiowa.edu/repositories/2/resources/16">University of Iowa Special Collections MsC0008, “Harrison Allspaugh Diaries Collection, 1861–1865”</a>. Some of the matches:</p>
<ul class="tight small">
<li>20 Feb 1863: “and very soon after they are mailed at home, <i>(Code)</i>” (DIY History 275/26854) = scan page 1, passage P01.</li>
<li>Feb 1864: “Supper at White’s”, “Was quite ill of my old disease all day”, “A crowd out at Cunningham’s for supper” = scan pages 2–3.</li>
<li>Jul–Nov 1864 volume, inside cover: “(No 7) … I will pay the finder $25.00 … H Allspaugh Co H 31” O V V I 14 AC”, with “[Code]” written down the margin.</li>
<li>13 Aug 1864: “<i>[12 lines of code, some deleted]</i> 14. Am getting quite well again.” = P12, the page Ren cracked first.</li>
<li>“Ira Marsh my friend and messmate”, killed at Resaca in May 1864, is the IRA of P03.</li>
</ul>
<p class="small muted">Iowa digitised the volumes in its Civil War Diaries and Letters collection, and volunteers transcribed the English on <a href="https://web.archive.org/web/2016/http://diyhistory.lib.uiowa.edu/">DIY History</a> (items 86, 270, 90, 274 and 275 cover the scan pages). Each passage card below links its DIY History page, where one exists, through the Internet Archive.</p>
</section>

<section id="key"><h2>The key</h2>
<p>One sign per letter. Ren found 21 letters from the 2012 photographs. This report adds three more, each from words where the sense leaves no doubt. Several signs are built from others: E = B + D, F = D + tick, P = B + tick, O = C + I.</p>
<table class="t"><tr><th>letter</th><th>sign</th><th>typed as</th><th>shape</th><th>source / example</th></tr>
{key_rows()}
</table>
<p class="small muted">Ren’s handwritten key: <a href="https://diarycodebreak.files.wordpress.com/2012/02/rosetta-stone.jpg">rosetta-stone.jpg</a> (on the 2012 blog). The sign shapes above are redrawn from it and from the scans.</p>
</section>

<section id="rules"><h2>Rules and decoys</h2>
<div class="two"><div>
<h3>What the writer does on purpose</h3>
<ul class="tight">
<li><b>Word divider</b>: a comma after every word, written even where a sentence goes on. <b>Period</b>: end of a sentence.</li>
<li><b>Capitals</b>: the first sign of a sentence, the pronoun I, and names (Augusta, Ann, Em, Mary, ?oll) are drawn <b>inside a loop</b> (written Ⓐ, Ⓘ, Ⓔ in the transcriptions). Sometimes the loop is an ornate flourish (P04).</li>
<li><b>Names are underlined</b>: Augusta, Ann, Cunninghams, Sally, the coward of P11.</li>
<li><b>T</b> is mostly an I-beam ⌶ rather than Ren’s 7, and A is often ∟ with an extra upright, so it looks like 4.</li>
</ul></div><div>
<h3>Decoy strokes (to be ignored)</h3>
<ul class="tight">
<li>An extra crossing stroke on \ or / makes it look like ×. Real E and decoyed B, D, P and F then look alike, so word shape decides.</li>
<li>Extra bars on // turn N into # or ≠, on = turn H into ≡ or ≢, and on Γ turn L into Ⅎ, which looks like E or F.</li>
<li>Extra uprights turn ∸ into + (I looking like X), ≡ into ∃ or ⌗, ∟ into 4 or ɯ, and ⨪ into + (C in COWARD).</li>
<li>The writer struck through some words with a squiggle (P12, P21a) and blotted others. The photocopy then loses fine dots, so ∸ (I), ⨪ (C) and ÷ (O) are often told apart only by context.</li>
</ul></div></div>
<div class="note">The decoys make a mechanical decipherment impossible: a crossed slash may be E, B, D or P. All readings here were made by eye. Each sign was read under the key with the decoy strokes discounted, and the word was accepted only when the remaining signs spelled it. Where they didn’t, the gap is marked <span class="unc">[…]</span> or —.</div>
</section>

<section id="diary"><h2>The secret diary, in order</h2>
<p class="small muted">Every passage with a reading. Click a date to jump to its card and scan. <span class="unc">[brackets]</span> = partly supported, — = not read, <s>struck</s> = crossed out by the writer.</p>
<div class="prose">
{diary_prose()}
</div>
</section>

<section id="viewer-sec"><h2>Page viewer</h2>
<p class="small muted">All 23 pages of the compiled scan. Boxes show the yellow-highlighted code, coloured by how far it is read (green = full, blue = mostly, amber = fragments, red = not read). Click a box for its reading; double-click to jump to the card.</p>
<div><button id="prev">◀</button> <select id="pg">{pages_opts}</select> <button id="next">▶</button> <label class="small"><input type="checkbox" id="hideb"> hide boxes</label></div>
<div id="vinfo" class="muted">Click a box.</div>
<div id="viewer"><div class="inner"><img id="pimg" src="img/pages/p01.jpg" alt="diary page"><svg class="ov" id="ov" preserveAspectRatio="none"></svg></div></div>
</section>

<section id="passages"><h2>All {len(passages)} passages</h2>
<p class="small muted">{esc(P["legend"]["glyphs"])} The scan crops are contrast-enhanced, which takes out the yellow highlighter.</p>
<div class="cards">
{"".join(card(p) for p in passages)}
</div>
</section>

<section id="tool"><h2>Encoder / decoder</h2>
<div class="two"><div>
<h3>Encode English</h3>
<textarea id="encIn">I could not be induced to visit a house of ill fame.</textarea>
<div><label class="small"><input type="checkbox" id="decoy" checked> add decoy strokes like the diarist</label>
<label class="small"><input type="checkbox" id="caps" checked> loop the capitals</label> <button id="reroll">re-roll decoys</button></div>
<div id="encOut"></div>
<div class="small muted" id="encTxt"></div>
<p class="small muted">J and Z never occur in the diary; they are shown as dashed letters.</p>
</div><div>
<h3>Decode</h3>
<p class="small">Click signs, or type them with the characters in the key’s “typed as” column (<code>∟ \ ⨪ / × '/ ∠ = ∸ ꝁ Γ ≡ // ÷ \' b z ∥ 7 ɯ ∧ ʙ + ∫</code>). Use <code>,</code> between words and <code>.</code> to end a sentence. Common look-alikes are accepted too: <code>4</code> = A, <code>x</code> = E, <code>I</code> = T, <code>||</code> = S, <code>&lt;</code> = K.</p>
<div class="kbd" id="kbd"></div>
<textarea id="decIn">∸ , ⨪÷ɯΓ/ , //÷7 , \\× , ∸///ɯ⨪×/ , 7÷ , ∧∸∥∸7 , ∟ , =÷ɯ∥× , ÷'/ , ∸ΓΓ , '/∟≡× .</textarea>
<pre id="decOut"></pre>
</div></div>
</section>

<section id="new"><h2>What is new compared with 2012</h2>
<ul class="tight">
<li><b>2012</b>: Ren’s 21-letter key and three sentences (P05a, P05b, the opening of P12). Larry’s partial readings of the eleven posted images covered P02a–P06, P09 and P12, for example “ABOUT THIS TIME IRA? GO AS TO CUNSONHAMS?”, “MARY BE MY SALT? TRIAL” and “QUASSTA”. Nothing was read from scan pages 7–11 or 13–23.</li>
<li><b>Here</b>:
 <ul>
 <li>the letters K, P and X;</li>
 <li>the conventions (looped capitals, underlined names, the decoy strokes listed above);</li>
 <li>corrected readings of the 2012 passages, for example AUGUSTA for “QUASSTA”, NEXT TRIAL for “SALT TRIAL”, PROMISED for “SHCMDSED” and ANXIOUS for “ASEIOSN”;</li>
 <li>first readings of P07a, P08, P10, P11, P13a–d, P14–P17, P18a, P20, P21a–b and P22–P23;</li>
 <li>dates for every passage, from the scan and the Iowa transcription;</li>
 <li>the diarist’s name and where the original volumes are.</li>
 </ul></li>
<li>P01, the 1863 “21 Boys” line, is in Latin letters, not the symbol alphabet. A 2012 commenter, Joseph DeVincentis, already saw it was a separate cipher. At 24 signs it is still unsolved.</li>
</ul>
</section>

<section id="open"><h2>Open questions</h2>
<ul class="tight">
<li><b>Readings limited by the photocopy</b>: P07b, P18b and most of P18c and P19. A clean scan of the original volumes (Iowa MsC0008, digitised in the Iowa Digital Library) would very likely finish them. Several passages the volunteers marked “[? code?]” (for example 90/4337, 90/4404 and the post-war pages 274/26812–26826) are not in the 2012 compilation at all.</li>
<li><b>Names</b>: the underlined name in P02b, “THA?ER” in P02c, the coward “M??R?IN” in P11, and ?OLL in P10 and P18c (Doll or Moll).</li>
<li><b>P01</b> (20 Feb 1863): a different, Latin-letter system, written a year before the symbol alphabet. It is too short to break alone; any further coded lines from the 1861–63 volumes would help.</li>
<li><b>J, Z</b> never occur. X (+ or ~) rests on two words, so it is tentative.</li>
</ul>
</section>

<section id="files"><h2>Sources and files</h2>
<ul class="tight small">
<li>Problem and scans: <a href="https://diarycodebreak.wordpress.com/2012/02/15/scanned-diary-available-see-link/">diarycodebreak.wordpress.com</a> (posts of 2–15 Feb 2012: Qingchun Ren’s key, and comments by Joseph DeVincentis and “Larry – IEOR Tools”). <a href="https://ergodicity.net/2012/02/17/civil-war-diary-code/">ergodicity.net, 17 Feb 2012</a>.</li>
<li>Original: <a href="https://aspace.lib.uiowa.edu/repositories/2/resources/16">University of Iowa Special Collections MsC0008, Harrison Allspaugh Diaries Collection 1861–1865</a> (gift of Lucy Shelton Stewart and Helen S. Claassen, 1954). English transcriptions: University of Iowa DIY History, items 272, 275, 314, 86, 270, 90, 274 (site offline; <a href="https://web.archive.org/web/2016/http://diyhistory.lib.uiowa.edu/">archived copy</a>).</li>
<li><a href="results/passages.json">results/passages.json</a>: every passage with date, context, signs as written, reading, confidence and notes. <a href="results/transcription.txt">results/transcription.txt</a>, <a href="results/plaintext.txt">results/plaintext.txt</a>, <a href="results/key.txt">results/key.txt</a>, <a href="results/boxes.json">results/boxes.json</a> (highlight boxes, 300 dpi).</li>
<li><a href="work/extract.py">work/extract.py</a>: renders the PDF, finds the yellow highlighter, writes the page images and the enhanced passage crops. <a href="work/zoom.py">work/zoom.py</a>: the enlargement helper used for reading. <a href="work/build_report.py">work/build_report.py</a>: builds this page and the results files.</li>
</ul>
</section>
</main>
<footer>Readings were made by eye from the 2012 photocopy scan; see each card’s confidence. Ren’s 2012 key is credited where used.</footer>

<script>
const D = {JS_DATA};
const SV = "http://www.w3.org/2000/svg";
// ---- glyph drawing
function rnd(seed){{let s=seed;return()=>{{s=(s*16807)%2147483647;return s/2147483647}}}}
let R = rnd(12345);
const DECOYS=["M9 31L31 13","M9 13L31 31","M8 22H32","M20 7V37","M6 16H34","M14 8V36","M26 8V36"];
function glyph(L,size,opts){{
  opts=opts||{{}};
  const k=D.key[L];
  if(!k||!k.d) return `<span class="gx">${{L}}</span>`;
  let s=`<svg class="g" width="${{size}}" height="${{Math.round(size*1.1)}}" viewBox="0 0 40 44"><path d="${{k.d}}"/>`;
  for(const [x,y] of k.dots) s+=`<circle cx="${{x}}" cy="${{y}}" r="2.6"/>`;
  if(opts.decoy) s+=`<path class="dec" d="${{DECOYS[Math.floor(R()*DECOYS.length)]}}"/>`;
  if(opts.cap) s+=`<ellipse cx="21" cy="22" rx="17" ry="20"/>`;
  return s+"</svg>";
}}
// ---- encoder
function encode(){{
  const t=document.getElementById("encIn").value, dec=document.getElementById("decoy").checked, caps=document.getElementById("caps").checked;
  let out="", txt="", startSent=true; R=rnd(window._seed||12345);
  const words=t.split(/(\\s+|[.!?]+)/);
  for(const w of words){{
    if(!w) continue;
    if(/^[.!?]+$/.test(w)){{ out+='<span class="cm">.</span> '; txt+=" . "; startSent=true; continue; }}
    if(/^\\s+$/.test(w)) continue;
    const letters=w.toUpperCase().replace(/[^A-Z]/g,"");
    if(!letters) continue;
    if(out && !/\\. $/.test(out)) {{ out+='<span class="cm">,</span>'; txt+=" , "; }}
    const isI = letters==="I", cap = caps && (startSent || isI || /^[A-Z]/.test(w) && w!==w.toUpperCase());
    [...letters].forEach((L,i)=>{{ out+=glyph(L,30,{{decoy: dec && R()<0.35, cap: cap && i===0}}); txt+=(D.key[L]&&D.key[L].sign)||L; }});
    startSent=false;
  }}
  document.getElementById("encOut").innerHTML=out||'<span class="muted">type something</span>';
  document.getElementById("encTxt").textContent=txt.trim();
}}
["encIn","decoy","caps"].forEach(id=>document.getElementById(id).addEventListener("input",encode));
document.getElementById("reroll").onclick=()=>{{window._seed=Math.floor(Math.random()*2e9)+1;encode()}};
encode();
// ---- decoder
const TOK=[["'/","F"],["\\\\'","P"],["//","N"],["||","S"],["∟","A"],["4","A"],["\\\\","B"],["⨪","C"],["/","D"],["×","E"],["x","E"],["X","E"],["∠","G"],["=","H"],["∸","I"],["ꝁ","K"],["<","K"],["Γ","L"],["≡","M"],["÷","O"],["b","Q"],["z","R"],["Z","R"],["∥","S"],["7","T"],["I","T"],["⌶","T"],["ɯ̲","U"],["ɯ","U"],["ш","U"],["∧","V"],["^","V"],["ʙ","W"],["+","X"],["∫","Y"]];
function decode(){{
  let s=document.getElementById("decIn").value, out="", i=0;
  while(i<s.length){{
    const c=s[i];
    if(c===","){{out+=" ";i++;continue}}
    if(c==="."){{out=out.trimEnd()+". ";i++;continue}}
    if(/\\s|\\u0332/.test(c)){{i++;continue}}
    let hit=null;
    for(const [t,L] of TOK) if(s.startsWith(t,i)){{hit=[t,L];break}}
    if(hit){{out+=hit[1];i+=hit[0].length}} else {{out+="?";i++}}
  }}
  document.getElementById("decOut").textContent=out.replace(/ +/g," ").trim();
}}
document.getElementById("decIn").addEventListener("input",decode); decode();
const kbd=document.getElementById("kbd");
for(const L of Object.keys(D.key)){{
  const k=D.key[L]; if(!k.d) continue;
  const b=document.createElement("button"); b.innerHTML=glyph(L,24)+`<span>${{L}}</span>`; b.title=L+" = "+k.sign;
  b.onclick=()=>{{const t=document.getElementById("decIn"); t.value+=(k.sign==="\\\\"?"\\\\":k.sign.replace("\\u0332","")); decode()}};
  kbd.appendChild(b);
}}
for(const [lab,ins] of [["word ,"," , "],["end ."," . "],["⌫",null],["clear","CLR"]]){{
  const b=document.createElement("button"); b.textContent=lab;
  b.onclick=()=>{{const t=document.getElementById("decIn"); if(ins==="CLR") t.value=""; else if(ins===null) t.value=[...t.value.trimEnd()].slice(0,-1).join(""); else t.value+=ins; decode()}};
  kbd.appendChild(b);
}}
// ---- page viewer
const ov=document.getElementById("ov"), pimg=document.getElementById("pimg"), sel=document.getElementById("pg"), vinfo=document.getElementById("vinfo");
ov.setAttribute("viewBox",`0 0 ${{D.pw}} ${{D.ph}}`);
let cur=1;
function show(p,hlPid){{
  cur=p; sel.value=p; pimg.src=`img/pages/p${{String(p).padStart(2,"0")}}.jpg`;
  ov.innerHTML="";
  for(const b of D.boxes.filter(b=>b.page===p)){{
    const P=D.passages[b.pid]||{{}}, r=document.createElementNS(SV,"rect");
    r.setAttribute("x",b.x-12); r.setAttribute("y",b.y-12); r.setAttribute("width",b.w+24); r.setAttribute("height",b.h+24); r.setAttribute("rx",12);
    r.setAttribute("class","bx "+(P.conf||"none")+(b.pid===hlPid?" hl":""));
    const t=document.createElementNS(SV,"title"); t.textContent=b.pid+": "+(P.reading||"not read"); r.appendChild(t);
    r.onclick=()=>{{[...ov.children].forEach(c=>c.classList.remove("hl")); r.classList.add("hl");
      vinfo.innerHTML=`<b><a href="#${{b.pid}}">${{b.pid}}</a></b> · ${{P.date}} — ${{P.reading?P.reading.replace(/</g,"&lt;"):'<span class="muted">not read</span>'}}`}};
    r.ondblclick=()=>jump(b.pid);
    ov.appendChild(r);
    if(b.pid===hlPid) r.onclick();
  }}
}}
function jump(pid){{const c=document.getElementById(pid); c.scrollIntoView({{behavior:"smooth",block:"start"}}); c.classList.add("flash"); setTimeout(()=>c.classList.remove("flash"),1600)}}
sel.onchange=()=>show(+sel.value);
document.getElementById("prev").onclick=()=>show(Math.max(1,cur-1));
document.getElementById("next").onclick=()=>show(Math.min(23,cur+1));
document.getElementById("hideb").onchange=e=>ov.style.display=e.target.checked?"none":"";
document.querySelectorAll("button.show").forEach(b=>b.onclick=()=>{{const P=D.passages[b.dataset.id]; show(P.page,b.dataset.id); document.getElementById("viewer-sec").scrollIntoView({{behavior:"smooth"}})}});
show(1);
</script>
</body>
</html>
'''
open(os.path.join(ROOT, "index.html"), "w").write(HTML)
print("index.html", len(HTML), "bytes;", counts)
