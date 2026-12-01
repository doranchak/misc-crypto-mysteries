#!/usr/bin/env python3
"""Build index.html for the "Расшифруй страну" (decipher the country) puzzle.

The scheme: number the 33-letter Russian alphabet А=1 ... Я=33 (Ё included),
read each word as a base-34 number, and write that number in base 27 with the
digits - (0), A (1) ... Z (26).  Decoding runs the other way.

The script checks every claim the page makes (the three hint words, the five
ciphertext words, the variant search) before writing the page.

Run from the repo root or this folder:  python3 build_report.py
"""
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

RU = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"   # 33 letters, Ё 7th
LAT = "-ABCDEFGHIJKLMNOPQRSTUVWXYZ"          # base-27 digits, '-' = 0
SRC_BASE, DST_BASE = 34, 27

CIPHER = ["AV-ACB", "CLPTXTYW", "HYXP", "OZF", "WKYRP"]
HINTS = [("ПЯТЁРКА", "BQSPDAXL", "“five”, the top school mark"),
         ("ЗАДАНИЕ", "AI-OOLWE", "“task” or “assignment”"),
         ("ДВОЙКА", "PDFBJO", "“two”, a failing mark")]
PLAIN = "СОСЕД ХОЗЯИНА ГОРЫ ИБН ЗИЯДА"
URL = ("https://www.reddit.com/r/ciphers/comments/1y950hg/"
       "%D0%BF%D0%BE%D0%BC%D0%BE%D0%B3%D0%B8%D1%82%D0%B5_%D1%80%D0%B5%D1%88%D0%B8%D1%82%D1%8C/")


def digits(n, b):
    out = []
    while n:
        out.append(n % b)
        n //= b
    return out[::-1] or [0]


def value(ds, b):
    n = 0
    for d in ds:
        n = n * b + d
    return n


def encode_word(w):
    ru = [RU.index(c) + 1 for c in w]
    n = value(ru, SRC_BASE)
    lat = digits(n, DST_BASE)
    return ru, n, lat, "".join(LAT[d] for d in lat)


def decode_word(w):
    lat = [LAT.index(c) for c in w]
    n = value(lat, DST_BASE)
    ru = digits(n, SRC_BASE)
    assert 0 not in ru, (w, ru)
    return lat, n, ru, "".join(RU[d - 1] for d in ru)


# ---------- checks ----------
for ru_w, lat_w, _ in HINTS:
    assert encode_word(ru_w)[3] == lat_w, (ru_w, encode_word(ru_w)[3], lat_w)
    assert decode_word(lat_w)[3] == ru_w
assert " ".join(decode_word(w)[3] for w in CIPHER) == PLAIN
for w in PLAIN.split():
    assert encode_word(w)[3] in CIPHER


# ---------- the variant search (how the scheme was pinned down) ----------
RU32 = RU.replace("Ё", "")


def variant_rows():
    """Every simple way to set the scheme up; count hint symbols reproduced.

    Alphabet with or without Ё, letters numbered from 0 or from 1, source base
    = alphabet size or one more, target base 26 (A=0..Z=25), 27 (-=0, A..Z) or
    28 (-, A..Z, then one extra symbol).  The digit-to-symbol map is the plain
    alphabetical one, not fitted.
    """
    total = sum(len(c) for _, c, _ in HINTS)
    rows = []
    for alpha, aname in ((RU, "33 (with Ё)"), (RU32, "32 (no Ё)")):
        for off in (0, 1):
            for sb in (len(alpha), len(alpha) + 1):
                for tb, tsym in ((26, "ABCDEFGHIJKLMNOPQRSTUVWXYZ"), (27, LAT), (28, LAT + "?")):
                    hit = 0
                    for w, c, _ in HINTS:
                        n = value([alpha.index("Е" if (ch == "Ё" and ch not in alpha) else ch) + off for ch in w], sb)
                        s = "".join(tsym[d] for d in digits(n, tb))
                        hit += sum(a == b for a, b in zip(s, c)) if len(s) == len(c) else 0
                    rows.append((aname, f"А = {off}", sb, tb, hit, total))
    return rows


VARIANTS = variant_rows()
assert sum(r[4] == r[5] for r in VARIANTS) == 1
best_other = max(r[4] for r in VARIANTS if r[4] != r[5])


# ---------- HTML pieces ----------
def esc(s):
    return html.escape(str(s))


def word_table(rows, kind):
    """rows: list of (input word, output word); kind 'enc' or 'dec'."""
    h = ['<table class="wt"><tr><th>word</th><th>digits</th><th>as one number</th><th>digits</th><th>word</th></tr>']
    for w in rows:
        if kind == "enc":
            a, n, b, out = encode_word(w)
            ad = " ".join(str(x) for x in a)
            bd = " ".join(str(x) for x in b)
            h.append(f'<tr><td class="ru">{esc(w)}</td><td class="mono">{ad} <span class="b">base 34</span></td>'
                     f'<td class="mono num">{n:,}</td><td class="mono">{bd} <span class="b">base 27</span></td>'
                     f'<td class="lat">{esc(out)}</td></tr>')
        else:
            a, n, b, out = decode_word(w)
            ad = " ".join(str(x) for x in a)
            bd = " ".join(str(x) for x in b)
            h.append(f'<tr><td class="lat">{esc(w)}</td><td class="mono">{ad} <span class="b">base 27</span></td>'
                     f'<td class="mono num">{n:,}</td><td class="mono">{bd} <span class="b">base 34</span></td>'
                     f'<td class="ru">{esc(out)}</td></tr>')
    h.append("</table>")
    return "".join(h)


def alpha_strip(chars, start, cls):
    return "".join(f'<span class="ac {cls}"><b>{esc(c)}</b><i>{i + start}</i></span>' for i, c in enumerate(chars))


def worked(w):
    ru, n, lat, out = encode_word(w)
    rows = []
    acc = 0
    for ch, d in zip(w, ru):
        new = acc * SRC_BASE + d
        rows.append(f'<tr><td class="ru">{ch} = {d}</td><td class="mono">{acc:,} × 34 + {d} = <b>{new:,}</b></td></tr>')
        acc = new
    div = []
    m = n
    while m:
        q, r = divmod(m, DST_BASE)
        div.append(f'<tr><td class="mono">{m:,} ÷ 27 = {q:,}</td><td class="mono">remainder <b>{r}</b></td>'
                   f'<td class="lat">{LAT[r]}</td></tr>')
        m = q
    return ("".join(rows), "".join(div), n, out)


ex_rows, ex_div, ex_n, ex_out = worked("ДВОЙКА")

var_html = ['<table class="vt"><tr><th>alphabet</th><th>numbering</th><th>read in base</th><th>write in base</th>'
            '<th>hint symbols reproduced</th></tr>']
for aname, off, sb, tb, hit, tot in VARIANTS:
    cls = ' class="win"' if hit == tot else ""
    var_html.append(f"<tr{cls}><td>{aname}</td><td>{off}</td><td>{sb}</td><td>{tb}</td><td>{hit} / {tot}</td></tr>")
var_html.append("</table>")
var_html = "".join(var_html)

hint_rows = "".join(
    f'<tr><td class="ru">{esc(r)}</td><td class="lat">{esc(c)}</td><td>{esc(m)}</td></tr>' for r, c, m in HINTS)

JS_DATA = json.dumps({"RU": RU, "LAT": LAT, "cipher": CIPHER, "hints": [[r, c] for r, c, _ in HINTS]},
                     ensure_ascii=False)

PAGE = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Decipher the country: solved</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#b4532a;--good:#1f6f43;--good-soft:#e1f1e7;--blue:#2457a6;--blue-soft:#e3ebf8;--warn:#c2410c;--warn-soft:#fde7d9;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}
@media (prefers-color-scheme: dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;--soft:#22272c;--accent:#e8895c;--good:#6cc08b;--good-soft:#1c3025;--blue:#86aef0;--blue-soft:#1d2738;--warn:#f0915a;--warn-soft:#3a2618}}}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.58 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header,main{{max-width:1060px;margin:0 auto;padding:0 24px}} header{{padding-top:28px}} main{{padding-bottom:80px}}
h1{{font-size:26px;margin:0 0 4px}} h1 .sub{{display:block;font-size:14px;font-weight:400;color:var(--muted);margin-top:4px}}
h2{{font-size:20px;margin:0 0 6px}} h3{{font-size:16px;margin:18px 0 4px}} section{{margin-top:36px}} a{{color:var(--accent)}} p{{margin:6px 0 10px}}
.status{{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:6px 10px;font-weight:600;margin-top:10px}}
.plain{{background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:8px;padding:14px 20px;margin:12px 0}}
.plain .ru{{font:700 22px/1.5 var(--mono);letter-spacing:.02em}} .plain .en{{color:var(--muted);margin-top:2px}}
.answer{{display:flex;flex-wrap:wrap;gap:10px;align-items:stretch;margin:14px 0}}
.answer .step{{flex:1 1 200px;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 14px}}
.answer .step b{{display:block;font-size:17px}} .answer .step span{{font-size:13px;color:var(--muted)}}
.answer .arrow{{align-self:center;color:var(--muted);font-size:20px}}
.answer .final{{border-color:var(--good);background:var(--good-soft)}} .answer .final b{{color:var(--good)}}
.mono{{font-family:var(--mono)}} .muted{{color:var(--muted)}} .small{{font-size:13px}}
.ru{{font-family:var(--mono);font-weight:700;color:var(--blue)}} .lat{{font-family:var(--mono);font-weight:700;color:var(--good)}}
figure.photo{{margin:10px 0}} figure.photo img{{max-width:100%;border:1px solid var(--line);border-radius:8px}} figure.photo figcaption{{font-size:13px;color:var(--muted)}}
table{{border-collapse:collapse;background:var(--panel);border:1px solid var(--line);border-radius:8px;font-size:14px;margin:8px 0}}
th,td{{padding:6px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}}
th{{background:var(--soft);font-size:12.5px;color:var(--muted);font-weight:600}}
td.num{{text-align:right}} .b{{font:11px -apple-system,sans-serif;color:var(--muted);margin-left:4px}}
.vt td{{padding:3px 10px;font-size:13px}} .vt tr.win td{{background:var(--good-soft);color:var(--good);font-weight:700}}
.strip{{display:flex;flex-wrap:wrap;gap:3px;margin:6px 0 12px}}
.ac{{display:inline-flex;flex-direction:column;align-items:center;width:31px;border-radius:5px;padding:2px 0}}
.ac b{{font:700 15px var(--mono)}} .ac i{{font:normal 11px var(--mono);color:var(--muted)}}
.ac.r{{background:var(--blue-soft)}} .ac.r b{{color:var(--blue)}} .ac.l{{background:var(--good-soft)}} .ac.l b{{color:var(--good)}}
.cols{{display:flex;flex-wrap:wrap;gap:18px;align-items:flex-start}}
.tool{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 18px;margin:14px 0}}
.tool h3{{margin-top:0}}
.tool textarea,.tool input[type=text]{{width:100%;font:16px/1.5 var(--mono);background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:8px 10px;resize:vertical}}
.tool button{{font:600 13px -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:var(--soft);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:5px 11px;cursor:pointer;margin:6px 6px 0 0}}
.tool button:hover{{border-color:var(--accent)}} .tool button:disabled{{opacity:.45;cursor:default}}
.tool button.ru,.tool button.lat{{font-family:var(--mono)}}
.tool .note{{font-size:13px;color:var(--warn);min-height:1em;margin:6px 0 0}}
.tool .out{{font:600 17px/1.6 var(--mono);background:var(--bg);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:6px;padding:8px 14px;margin:6px 0 4px;white-space:pre-wrap;min-height:2.4em;word-break:break-word}}
.io{{display:grid;grid-template-columns:1fr 1fr;gap:16px}} @media (max-width:720px){{.io{{grid-template-columns:1fr}}}}
.io label{{font-size:13px;color:var(--muted);display:block;margin-bottom:3px}}
/* visualiser */
#vis .row{{display:flex;flex-wrap:wrap;gap:4px;margin:6px 0}}
#vis .tile{{display:inline-flex;flex-direction:column;align-items:center;min-width:38px;border:1px solid var(--line);border-radius:6px;padding:3px 4px;transition:opacity .2s,background .2s}}
#vis .tile b{{font:700 19px var(--mono)}} #vis .tile i{{font:normal 12px var(--mono);color:var(--muted)}}
#vis .tile.src b{{color:var(--blue)}} #vis .tile.dst b{{color:var(--good)}}
#vis .tile.on{{background:var(--warn-soft);border-color:var(--warn)}}
#vis .tile.off{{opacity:.18}}
#vis table td{{font-family:var(--mono);font-size:14px;padding:4px 10px;transition:opacity .2s,background .2s}}
#vis tr.off td{{opacity:.15}} #vis tr.on td{{background:var(--warn-soft)}}
#vis .big{{font:700 18px var(--mono);margin:4px 0}}
#vis .lbl{{font-size:12.5px;color:var(--muted);font-weight:600;text-transform:uppercase;letter-spacing:.04em;margin-top:12px}}
#vis .ctrl{{display:flex;flex-wrap:wrap;align-items:center;gap:4px;margin-top:8px}}
#vis .ctrl span{{font-size:13px;color:var(--muted);margin-left:8px}}
.presets{{margin:2px 0 8px}}
details summary{{cursor:pointer;color:var(--accent)}}
</style>
</head>
<body>
<header>
<h1>Decipher the country<span class="sub">«Расшифруй страну» – a computer-science class puzzle from Russia, posted to r/ciphers as
<a href="{URL}">«Помогите решить» (“Help me solve it”)</a> by u/Foreign_Copy3169 on 30 November 2026</span></h1>
<div class="status">Solved: each word is a number written in base 34, rewritten in base 27</div>
</header>
<main>
<section>
<h2>Answer</h2>
<div class="plain"><div class="ru">{esc(PLAIN)}</div>
<div class="en">“The neighbour of the owner of Ibn Ziyad’s mountain”</div></div>
<div class="answer">
<div class="step"><b>Ibn Ziyad’s mountain</b><span>= Gibraltar, from Arabic <i>Jabal Ṭāriq</i>, “Tariq’s mountain”.
It is named after Tariq ibn Ziyad, who landed there in 711.</span></div>
<div class="arrow">→</div>
<div class="step"><b>its owner</b><span>= the United Kingdom. Gibraltar has been British since 1704 (ceded by Spain in 1713) and is now a
British Overseas Territory.</span></div>
<div class="arrow">→</div>
<div class="step final"><b>the owner’s neighbour: Ireland</b><span>Ireland is the only country with a land border with the UK
(in Northern Ireland).</span></div>
</div>
<p>The decipherment is certain: the method reproduces all three of the teacher’s hint words exactly, and all five ciphertext words come
out as real Russian words. The country is my reading of the riddle. The clue calls Tariq by his patronymic “ibn Ziyad” (“son of
Ziyad”), which hides the familiar name <i>Jabal Tariq</i>. “Neighbour of the owner” then points to Ireland. If the teacher meant
Gibraltar’s own neighbour, the answer would be Spain, but the wording names the owner. If sea neighbours counted, France
would also qualify.</p>
</section>

<section>
<h2>The puzzle</h2>
<figure class="photo"><img src="images/sheet.jpg" alt="Printed sheet: Расшифруй страну: AV-ACB CLPTXTYW HYXP OZF WKYRP, with three hint words">
<figcaption>The sheet, rotated upright and cropped from the posted photo (full photo: <a href="images/original.jpg">images/original.jpg</a>).</figcaption></figure>
<p><b>Расшифруй страну</b> (“decipher the country”):</p>
<div class="plain" style="border-left-color:var(--accent)"><div class="lat" style="font-size:22px">AV-ACB CLPTXTYW<br>HYXP OZF WKYRP</div></div>
<p><b>Подсказка</b> (“hint”):</p>
<table><tr><th>Russian word</th><th>enciphered</th><th>meaning</th></tr>{hint_rows}</table>
<p class="muted small">The poster wrote: “I’m in 8th grade. Our computer-science teacher gave us a problem for grades up to 11. In 15
years only 3 people have solved it. Help! The task hides a description of a country.” The hint words are a classroom joke:
the top mark, the task and the failing mark.</p>
</section>

<section>
<h2>How it works</h2>
<p>The cipher is a change of number base, a standard topic in Russian school informatics. Each word is treated as a number.</p>
<p><b>1. Letters are digits in base 34.</b> The full Russian alphabet, Ё included, is numbered from 1:</p>
<div class="strip">{alpha_strip(RU, 1, "r")}</div>
<p>The letters run from 1 to 33, so a word is a number in base 34, the smallest base that has a digit 33. The digit 0 is never used.</p>
<p><b>2. The number is rewritten in base 27.</b> The output digits are the hyphen for 0, then the Latin alphabet:</p>
<div class="strip">{alpha_strip(LAT, 0, "l")}</div>
<p>So the hyphens in <span class="lat">AV-ACB</span> and <span class="lat">AI-OOLWE</span> are not punctuation. Each is a zero digit
inside the number. Spaces separate words, and each word is converted on its own.</p>

<h3>Worked example: ДВОЙКА → PDFBJO</h3>
<div class="cols">
<div><p class="small muted" style="margin:0">Read the letters as base 34, one digit at a time:</p>
<table>{ex_rows}</table></div>
<div><p class="small muted" style="margin:0">Divide by 27 until nothing is left. The remainders are the new digits:</p>
<table>{ex_div}</table>
<p class="small">Read the remainders from the bottom up: 16 4 6 2 10 15 = <span class="lat">{ex_out}</span>.</p></div>
</div>
<p>The number grows by one digit only now and then, because 34 is only a little larger than 27. That is why ПЯТЁРКА and
ЗАДАНИЕ (7 letters) become 8 symbols, while ДВОЙКА (6) stays at 6.</p>

<h3>The hint words</h3>
{word_table([h[0] for h in HINTS], "enc")}
<h3>The ciphertext</h3>
{word_table(CIPHER, "dec")}
<p class="small muted">Decoding runs the same arithmetic backwards: read the Latin word in base 27, then write the number in base 34.
A wrong method would often produce a base-34 digit 0, which has no letter. None of the five words does.</p>
</section>

<section id="vis">
<h2>Step-by-step visualiser</h2>
<div class="tool">
<p class="small muted" style="margin-top:0">Type a Russian word to encode it, or a Latin word (letters and hyphens) to decode it. Step
through the arithmetic with the buttons or the ← → keys.</p>
<div class="presets" id="presets"></div>
<input type="text" id="visIn" value="ДВОЙКА" spellcheck="false" aria-label="Word to convert">
<p class="note" id="visNote"></p>
<div class="lbl" id="visL1"></div>
<div class="row" id="visSrc"></div>
<div class="cols">
<div><div class="lbl" id="visL2"></div><table id="visBuild"></table></div>
<div><div class="lbl" id="visL3"></div><table id="visDiv"></table></div>
</div>
<div class="lbl" id="visL4"></div>
<div class="row" id="visDst"></div>
<div class="ctrl"><button id="visFirst">⏮ Start</button><button id="visPrev">◀ Back</button><button id="visNext">Next ▶</button>
<button id="visAll">Show all</button><span id="visStep"></span></div>
</div>
</section>

<section id="tool">
<h2>Encode and decode</h2>
<div class="tool">
<div class="io">
<div><label for="encIn">Russian text → cipher</label>
<textarea id="encIn" rows="3" spellcheck="false">{esc(PLAIN)}</textarea>
<div class="out" id="encOut"></div><p class="note" id="encNote"></p></div>
<div><label for="decIn">cipher → Russian text</label>
<textarea id="decIn" rows="3" spellcheck="false">{esc(" ".join(CIPHER))}</textarea>
<div class="out" id="decOut"></div><p class="note" id="decNote"></p></div>
</div>
<p class="small muted">Each run of Russian letters, or of Latin letters and hyphens, is one word. Other characters pass through
unchanged. Е and Ё are different letters (6 and 7). Case is ignored. A hyphen in the Russian text cannot be enciphered, because the
hyphen is the digit 0 in the cipher. Write it as a space instead.</p>
</div>
</section>

<section>
<h2>How the method was found</h2>
<p>Three things on the sheet point away from an ordinary letter cipher:</p>
<ul>
<li><b>Lengths change.</b> Seven Russian letters become 8 symbols, but six stay at 6. A substitution keeps the length.</li>
<li><b>No letter-for-letter key fits.</b> ПЯТЁРКА and ДВОЙКА both end in -КА, but their enciphered forms end in -XL and
-JO.</li>
<li><b>A hyphen sits inside the words.</b> It appears in the third place of both <span class="lat">AV-ACB</span> and
<span class="lat">AI-OOLWE</span>, so it is a symbol of the cipher, not punctuation from the plaintext.</li>
</ul>
<p>A computer-science teacher, words that grow a little, and a 27th symbol suggest changing the base of a number: the 33-letter
alphabet goes in, and 26 letters plus one extra symbol come out. Rewriting a base-34 number in base 27 makes it about 7% longer, so a
word gains one symbol or none, depending on its first letters. That fits 7 → 8 and 6 → 6. There are only a few natural ways to set this up, so I tried them all. In each one the output symbols are
in plain alphabetical order, with no fitting to the hints:</p>
<details><summary>All {len(VARIANTS)} variants and how many of the {VARIANTS[0][5]} hint symbols each reproduces</summary>
{var_html}
</details>
<p>Exactly one variant reproduces all {VARIANTS[0][5]} hint symbols. The next best manages {best_other}, which is what chance gives.
In the winning variant, the hyphen is the digit 0 and A–Z are 1–26, the most obvious choice. Applied to the ciphertext, it gives five
Russian words that form a grammatical phrase.</p>
</section>

<section>
<h2>Source</h2>
<p class="small">Puzzle photo posted by u/Foreign_Copy3169 in <a href="{URL}">r/ciphers, 30 November 2026</a>. When this page was
written, the thread had no answers.<br>
Files: <code>images/original.jpg</code> (the posted photo), <code>images/sheet.jpg</code> (upright crop),
<code>build_report.py</code> (writes this page; it checks the hint words, the ciphertext and the variant table before writing).</p>
</section>
</main>

<script>
(function () {{
const D = {JS_DATA};
const RU = D.RU, LAT = D.LAT, SB = 34n, TB = 27n;
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[c]);
const fmt = n => n.toString().replace(/\\B(?=(\\d{{3}})+(?!\\d))/g, ',');

// one word -> {{src:[{{ch,d}}], build:[{{acc,d,val}}], div:[{{n,q,r}}], dst:[{{ch,d}}], ok, bad}}
function convert(word) {{
  const isRu = /[А-ЯЁ]/.test(word);
  const inA = isRu ? RU : LAT, inOff = isRu ? 1 : 0, inB = isRu ? SB : TB;
  const outA = isRu ? LAT : RU, outOff = isRu ? 0 : 1, outB = isRu ? TB : SB;
  const src = [...word].map(ch => ({{ ch, d: inA.indexOf(ch) + inOff }}));
  const build = []; let acc = 0n;
  for (const s of src) {{ const v = acc * inB + BigInt(s.d); build.push({{ acc, d: s.d, val: v }}); acc = v; }}
  const div = []; let m = acc;
  while (m > 0n) {{ div.push({{ n: m, q: m / outB, r: Number(m % outB) }}); m = m / outB; }}
  const dst = div.slice().reverse().map(x => ({{ d: x.r, ch: (x.r - outOff >= 0) ? outA[x.r - outOff] : null }}));
  return {{ isRu, inB: Number(inB), outB: Number(outB), src, build, div, dst, value: acc,
           bad: dst.some(x => x.ch === null), lead0: !isRu && word[0] === '-' }};
}}
const show = c => c.dst.map(x => x.ch === null ? '□' : x.ch).join('');

// ---------- encoder / decoder ----------
function runText(text, toCipher) {{
  const T = text.toUpperCase(), re = toCipher ? /[А-ЯЁ]+/g : /[A-Z-]+/g;
  let out = '', last = 0, bad = 0, hy = false, lead = 0;
  for (const m of T.matchAll(re)) {{
    out += T.slice(last, m.index); last = m.index + m[0].length;
    if (!toCipher && /^-+$/.test(m[0])) {{ out += m[0]; continue; }}
    const c = convert(m[0]); if (c.bad) bad++; if (c.lead0) lead++;
    out += show(c);
  }}
  const rest = T.slice(last); out += rest;
  if (toCipher && /-/.test(T)) hy = true;
  const notes = [];
  if (bad) notes.push(bad + ' word(s) give a base-34 digit 0, which has no letter (□): not valid ciphertext.');
  if (lead) notes.push('A word starting with “-” has a leading zero; the encoder never writes one.');
  if (hy) notes.push('The hyphen is a cipher digit; hyphens in the Russian text were passed through and will not decode back.');
  return [out, notes.join(' ')];
}}
function enc() {{ const [o, n] = runText($('encIn').value, true); $('encOut').textContent = o; $('encNote').textContent = n; }}
function dec() {{ const [o, n] = runText($('decIn').value, false); $('decOut').textContent = o; $('decNote').textContent = n; }}
$('encIn').addEventListener('input', enc); $('decIn').addEventListener('input', dec); enc(); dec();

// ---------- visualiser ----------
let V = null, step = 0, total = 0;
const presets = [...D.cipher, ...D.hints.map(h => h[0])];
$('presets').innerHTML = presets.map(p => `<button class="${{/[А-ЯЁ]/.test(p) ? 'ru' : 'lat'}}">${{esc(p)}}</button>`).join('');
$('presets').addEventListener('click', e => {{ const b = e.target.closest('button'); if (!b) return; $('visIn').value = b.textContent; load(); }});

function load() {{
  const raw = $('visIn').value.toUpperCase().replace(/\\s+/g, '');
  const ru = /[А-ЯЁ]/.test(raw);
  const clean = ru ? raw.replace(/[^А-ЯЁ]/g, '') : raw.replace(/[^A-Z-]/g, '');
  $('visNote').textContent = clean !== raw ? 'Ignored: ' + [...new Set([...raw].filter(ch => !clean.includes(ch)))].join(' ') : '';
  if (!clean || /^-+$/.test(clean)) {{ V = null; render(); return; }}
  V = convert(clean.slice(0, 40)); total = V.build.length + V.div.length + 1; step = 0; render();
}}
function render() {{
  if (!V) {{ ['visSrc','visBuild','visDiv','visDst','visL1','visL2','visL3','visL4','visStep'].forEach(i => $(i).innerHTML = ''); return; }}
  const nb = V.build.length, nd = V.div.length;
  const sIn = V.isRu ? 'src' : 'dst', sOut = V.isRu ? 'dst' : 'src';
  $('visL1').textContent = (V.isRu ? 'Russian letters' : 'Cipher symbols') + ' → digits (base ' + V.inB + ')';
  $('visSrc').innerHTML = V.src.map((s, i) => `<span class="tile ${{sIn}} ${{step >= 1 && step <= nb && i === step - 1 ? 'on' : ''}}"><b>${{esc(s.ch)}}</b><i>${{s.d}}</i></span>`).join('');
  $('visL2').textContent = 'Read as one number';
  $('visBuild').innerHTML = V.build.map((b, i) => {{
    const st = i + 1, cls = step < st ? 'off' : (step === st ? 'on' : '');
    return `<tr class="${{cls}}"><td>${{fmt(b.acc)}} × ${{V.inB}} + ${{b.d}}</td><td>= <b>${{fmt(b.val)}}</b></td></tr>`;
  }}).join('');
  $('visL3').textContent = 'Divide by ' + V.outB + ', keep remainders';
  $('visDiv').innerHTML = V.div.map((x, i) => {{
    const st = nb + i + 1, cls = step < st ? 'off' : (step === st ? 'on' : '');
    const ch = (x.r - (V.isRu ? 0 : 1)) >= 0 ? (V.isRu ? LAT : RU)[x.r - (V.isRu ? 0 : 1)] : '□';
    return `<tr class="${{cls}}"><td>${{fmt(x.n)}} ÷ ${{V.outB}} = ${{fmt(x.q)}}</td><td>remainder <b>${{x.r}}</b></td><td><b>${{esc(ch)}}</b></td></tr>`;
  }}).join('');
  $('visL4').textContent = 'Remainders bottom-up → ' + (V.isRu ? 'cipher symbols' : 'Russian letters') + (V.bad ? ' (□ = digit 0, no letter: not valid ciphertext)' : '');
  // dst tile k (left to right) comes from division row nd-1-k, revealed at step nb+nd-k
  $('visDst').innerHTML = V.dst.map((x, k) => {{
    const st = nb + nd - k, cls = step < st ? 'off' : (step === st ? 'on' : '');
    return `<span class="tile ${{sOut}} ${{cls}}"><b>${{x.ch === null ? '□' : esc(x.ch)}}</b><i>${{x.d}}</i></span>`;
  }}).join('');
  const what = step === 0 ? 'start' : step <= nb ? 'reading digit ' + step + ' of ' + nb : 'division ' + (step - nb) + ' of ' + nd + (step === nb + nd ? ' · result ' + show(V) : '');
  $('visStep').textContent = 'step ' + step + ' / ' + (total - 1) + ' · ' + what;
  $('visFirst').disabled = $('visPrev').disabled = step === 0; $('visNext').disabled = $('visAll').disabled = step >= total - 1;
}}
const go = s => {{ if (!V) return; step = Math.max(0, Math.min(total - 1, s)); render(); }};
$('visFirst').onclick = () => go(0); $('visPrev').onclick = () => go(step - 1);
$('visNext').onclick = () => go(step + 1); $('visAll').onclick = () => go(total - 1);
document.addEventListener('keydown', e => {{
  if (e.target.tagName === 'TEXTAREA' || e.target.tagName === 'INPUT') return;
  if (e.key === 'ArrowRight') go(step + 1);
  if (e.key === 'ArrowLeft') go(step - 1);
}});
$('visIn').addEventListener('input', load);
load();
window.__dc = {{ convert, runText, show }};   // for testing
}})();
</script>
</body>
</html>
"""

with open(os.path.join(HERE, "index.html"), "w", encoding="utf-8") as f:
    f.write(PAGE)
print("wrote index.html;", sum(r[4] == r[5] for r in VARIANTS), "winning variant; next best", best_other,
      "of", VARIANTS[0][5])
