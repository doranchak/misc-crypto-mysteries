#!/usr/bin/env python3
"""Decipher the SpaceHey blog cipher and write index.html.

ciphertext.txt is the enciphered part of the post, one line per line of the
PDF (lines 1-22 = part 1, lines 23-26 = part 2, the final paragraph).
Run from this folder:  python3 build_report.py
"""
import html
from collections import Counter

KEY = "icarus"
LINES = open("ciphertext.txt").read().rstrip("\n").split("\n")
PART2_START = 22                      # index of the first line of the last paragraph

# paragraphs of the post, as ranges of PDF lines (end exclusive)
PARAS = [(0, 4, "p"), (4, 8, "p"), (8, 10, "p"), (10, 12, "p"), (12, 15, "p"),
         (15, 17, "li"), (17, 19, "li"), (19, 22, "li"), (22, 26, "p2")]


def shift(text, key, sign, start=0):
    """Shift each letter by sign * key letter; other characters pass through
    and do not use up a key letter. Case is kept."""
    out, k = [], start
    for ch in text:
        if ch.isalpha():
            base = 97 if ch.islower() else 65
            out.append(chr((ord(ch) - base + sign * (ord(key[k % len(key)]) - 97)) % 26 + base))
            k += 1
        else:
            out.append(ch)
    return "".join(out), k


def key_line(text, key, start):
    out, k = [], start
    for ch in text:
        if ch.isalpha():
            out.append(key[k % len(key)])
            k += 1
        else:
            out.append(" ")
    return "".join(out), k


def ic(seq):
    n = len(seq)
    return sum(v * (v - 1) for v in Counter(seq).values()) / (n * (n - 1))


# --- decipher ------------------------------------------------------------
rows = []            # (part, ct, key, pt)
k = 0
for i, line in enumerate(LINES):
    if i == PART2_START:
        k = 0        # part 2 starts on key letter 1 (it also does if the key ran on: 1464 % 6 == 0)
    sign = -1 if i < PART2_START else +1
    kl, _ = key_line(line, KEY, k)
    pt, k = shift(line, KEY, sign, k)
    rows.append((1 if i < PART2_START else 2, line, kl, pt))

part1_letters = sum(c.isalpha() for p, ct, _, _ in rows if p == 1 for c in ct)
part2_text = "\n".join(ct for p, ct, _, _ in rows if p == 2)
p2 = [ord(c) - 97 for c in part2_text.lower() if c.isalpha()]

# what part 2 looks like if you just keep subtracting ICARUS
p2_naive, _ = shift(part2_text, KEY, -1, part1_letters)

# periodicity of part 2 alone
ic_rows = []
for p in range(1, 25):
    cols = [[c for c in p2[j::p]] for j in range(p)]
    ic_rows.append((p, sum(ic(c) for c in cols) / p))

# solve each of the 6 columns of part 2 by English letter frequencies
ENG = [8.17, 1.49, 2.78, 4.25, 12.7, 2.23, 2.02, 6.09, 6.97, .15, .77, 4.03, 2.41,
       6.75, 7.51, 1.93, .1, 5.99, 6.33, 9.06, 2.76, .98, 2.36, .15, 1.97, .07]
solved_key = ""
for j in range(6):
    col = p2[j::6]
    best = max(range(26), key=lambda s: sum(ENG[(c - s) % 26] for c in col))
    solved_key += chr(best + 97)
neg_key = "".join(chr((-(ord(c) - 97)) % 26 + 97) for c in KEY)
assert solved_key == neg_key == "syajgi", (solved_key, neg_key)

# both routes give the same text
alt, _ = shift(part2_text, solved_key, -1)
assert alt == "\n".join(pt for p, _, _, pt in rows if p == 2)

# --- plaintext paragraphs ------------------------------------------------
def para_text(a, b):
    return " ".join(rows[i][3] for i in range(a, b))

E = html.escape
pt_html = []
in_list = False
for a, b, kind in PARAS:
    t = E(para_text(a, b))
    if kind == "li":
        if not in_list:
            pt_html.append("<ul>")
            in_list = True
        pt_html.append(f"<li>{t}</li>")
        continue
    if in_list:
        pt_html.append("</ul>")
        in_list = False
    if kind == "p2":
        pt_html.append(f'<p class="part2"><span class="tag">part 2</span>{t}</p>')
    else:
        pt_html.append(f"<p>{t}</p>")
pt_html = "\n".join(pt_html)

# --- interlinear --------------------------------------------------------
def interlinear(part):
    out = []
    for n, (p, ct, kl, pt) in enumerate(rows, 1):
        if p != part:
            continue
        out.append(f'<div class="il"><span class="ln">{n}</span><pre>'
                   f'<span class="c">{E(ct)}</span>\n'
                   f'<span class="k{part}">{E(kl)}</span>\n'
                   f'<span class="p">{E(pt)}</span></pre></div>')
    return "\n".join(out)

ic_html = "\n".join(
    f'<tr class="{"hi" if p % 6 == 0 else ""}"><td class="n">{p}</td><td class="n">{v:.3f}</td></tr>'
    for p, v in ic_rows[:12])
ic_html2 = "\n".join(
    f'<tr class="{"hi" if p % 6 == 0 else ""}"><td class="n">{p}</td><td class="n">{v:.3f}</td></tr>'
    for p, v in ic_rows[12:])

neg_rows = "".join(
    f"<tr><td>{c.upper()}</td><td class='n'>{ord(c)-97}</td><td class='n'>&minus;{ord(c)-97} &equiv; {(-(ord(c)-97)) % 26}</td>"
    f"<td><b>{chr((-(ord(c)-97)) % 26 + 97).upper()}</b></td><td><b>{solved_key[i].upper()}</b></td></tr>"
    for i, c in enumerate(KEY))

part1_lines = sum(1 for r in rows if r[0] == 1)
v6 = [v for p, v in ic_rows if p % 6 == 0]
vo = [v for p, v in ic_rows if p % 6]
lo6, hi6, lo, hi = min(v6), max(v6), min(vo), max(vo)
n_p2 = len(p2)

ct_js = E("\n".join(LINES))

PAGE = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SpaceHey blog post cipher: deciphered</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
  --accent:#7a3e9d;--blue:#2a6f97;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;
  --k1:#2a6f97;--k2:#b4532a;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}
@media (prefers-color-scheme:dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;
  --soft:#22272c;--accent:#c79be3;--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018;
  --k1:#6db3dc;--k2:#e8915f}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header,main{{max-width:1180px;margin:0 auto;padding:0 22px}}
header{{padding-top:28px}}
h1{{font-size:27px;margin:0 0 4px;letter-spacing:-.01em}}
h2{{font-size:21px;margin:0 0 8px}}
h3{{font-size:16px;margin:22px 0 6px}}
.sub{{color:var(--muted);font-size:14px}}
section{{margin-top:40px}}
a{{color:var(--blue)}}
.status{{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}}
.muted{{color:var(--muted)}} .small{{font-size:13px}}
code{{font-family:var(--mono);background:var(--soft);padding:1px 5px;border-radius:4px;font-size:13px}}
.plain{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:8px 26px 10px;font-size:16px;line-height:1.6}}
.plain p,.plain li{{margin:12px 0}}
.plain .part2{{border-left:4px solid var(--k2);padding-left:12px}}
.plain .tag{{display:inline-block;font:600 11px var(--mono);color:var(--k2);border:1px solid var(--k2);border-radius:4px;padding:0 5px;margin-right:8px;vertical-align:2px}}
.plain .clear{{color:var(--muted);font-style:italic}}
.hints{{display:flex;flex-wrap:wrap;gap:12px;margin-top:10px}}
.hint{{background:#fff;border:1px solid var(--line);border-radius:8px;padding:8px 10px;text-align:center}}
.hint img{{height:30px;width:auto;display:block;margin:0 auto}}
.hint b{{display:block;font:700 20px var(--mono);color:#7a3e9d;margin-top:4px}}
.keybig{{font:700 30px var(--mono);letter-spacing:.25em;color:var(--accent)}}
.twocol{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px;align-items:start}}
@media (max-width:860px){{.twocol{{grid-template-columns:1fr}}}}
table{{border-collapse:collapse;background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden;font-size:14px}}
th,td{{padding:5px 12px;border-bottom:1px solid var(--line);text-align:left}}
th{{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}}
tr:last-child td{{border-bottom:0}}
td.n,th.n{{text-align:right;font-variant-numeric:tabular-nums}}
tr.hi td{{background:var(--good-soft);font-weight:700}}
.ics{{display:flex;gap:14px;flex-wrap:wrap}}
.il{{display:flex;gap:10px;align-items:flex-start;padding:6px 0;border-bottom:1px solid var(--line)}}
.il .ln{{width:22px;flex:none;text-align:right;color:var(--muted);font-size:12px;padding-top:2px}}
.il pre{{margin:0;font:13px/1.45 var(--mono);overflow-x:auto}}
.il .c{{color:var(--muted)}}
.il .k1{{color:var(--k1);opacity:.8}}
.il .k2{{color:var(--k2);opacity:.9}}
.il .p{{color:var(--ink);font-weight:600}}
.legend span{{font:600 13px var(--mono)}}
.note{{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px}}
.eq{{font:15px var(--mono);background:var(--soft);border-radius:6px;padding:10px 14px;line-height:1.8}}
figure{{margin:0}}
figure img{{width:100%;height:auto;border:1px solid var(--line);border-radius:8px;display:block;background:#fff}}
figcaption{{font-size:13px;color:var(--muted);margin-top:6px}}
ul.notes li,ol.steps li{{margin:7px 0}}
textarea{{width:100%;height:170px;font:13px var(--mono);padding:8px 10px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink)}}
.tool input{{font:15px var(--mono);padding:5px 8px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink);width:140px}}
.tool button{{font:14px inherit;padding:6px 12px;border-radius:6px;border:1px solid var(--blue);background:var(--blue);color:#fff;cursor:pointer;margin:6px 6px 6px 0}}
.tool button.alt{{background:transparent;color:var(--blue)}}
#out{{white-space:pre-wrap;font:13px/1.5 var(--mono);background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:10px 12px;min-height:60px}}
footer{{max-width:1180px;margin:50px auto 60px;padding:0 22px;font-size:13px;color:var(--muted)}}
</style>
</head>
<body>
<header>
<h1>SpaceHey blog post cipher: deciphered</h1>
<div class="sub">Source: the SpaceHey blog entry <a href="https://blog.spacehey.com/entry?id=2258617">“what the fuck happened to bliish??”</a>
by <i>Ryan Gosling Fanpage</i> (published 13 Nov 2026; captured 29 Nov 2026 as
<a href="what%20the%20fuck%20happened%20to%20bliish__%20-%20Ryan%20Gosling%20Fanpage's%20Blog%20_%20SpaceHey.pdf">this PDF</a>).
After a few paragraphs about the small “retro-web” social site bliish, the author writes
<i>“i dont want the wrong people getting a read in on this blog … so there's kind of a hint for you all (not that it's hard to spot.)”</i>
and then posts a block of gibberish.</div>
<div class="status">Solved: Vigenère cipher, key ICARUS (the bold letters). The last paragraph was enciphered in the wrong direction.</div>
</header>
<main>

<section id="answer">
<h2>What it says</h2>
<p>The hidden text recommends <b>SproutSpot</b> (“sprout”) as a bliish alternative. The author keeps it hidden so that people on bliish don't read it.
Spelling, capitals and punctuation are the author's own. The unenciphered sentence at the end of the post is shown in grey.</p>
<div class="plain">
{pt_html}
<p class="clear">well, i bet that wall of text was an interesting read (if you could read it, that is.). see ya around :)</p>
</div>
</section>

<section id="key">
<h2>The key: six bold letters</h2>
<p>Six single letters in the readable part of the post are set in bold. In order they spell the key:</p>
<div class="hints">
{"".join(f'<div class="hint"><img src="images/hint-{c}.png" alt="bold {c}"><b>{c.upper()}</b></div>' for c in KEY)}
</div>
<p class="keybig" style="margin:14px 0 4px">ICARUS</p>
<p class="muted small">“(not that it's hard to <b>s</b>pot.)” ends the hint and also gives the last bold letter.</p>
</section>

<section id="method">
<h2>How the cipher works</h2>
<div class="twocol">
<div>
<h3>Part 1: lines 1–{part1_lines} ({part1_letters:,} letters)</h3>
<p>This is a standard Vigenère cipher with key <code>ICARUS</code>. Only letters are enciphered. Spaces, punctuation and line breaks
stay as they are and do not use up a key letter. Upper and lower case are kept: <code>WVVZWUTZHY!</code> is <code>WEBHOSTING!</code>.
The key runs through all of part 1 without restarting. Its lines begin at every position of the key, and they all read correctly.
To decipher, <b>subtract</b> the key letter (A=0 … Z=25):</p>
<div class="eq">a − I = a − 8 = s<br>q − C = q − 2 = o &nbsp;&nbsp;→ “<b>so</b> i mentioned …”</div>
</div>
<div>
<h3>Part 2: the last paragraph (lines 23–26, {n_p2} letters)</h3>
<p>Here the key starts again at its first letter, but the author shifted the letters the other way. To read it, <b>add</b> the key:</p>
<div class="eq">s + I = s + 8 = a<br>q + C = q + 2 = s &nbsp;&nbsp;→ “<b>as</b> much as i believe …”</div>
<p>Most online Vigenère tools have <i>Encrypt</i> and <i>Decrypt</i> buttons. Running <i>Decrypt</i> on plain text gives exactly this result.
That is the likeliest cause, and it explains the commenter's note that “something went wrong with the encryption of the last part”.
In textbook terms, part 2 is a variant Beaufort cipher with the same key.</p>
</div>
</div>
</section>

<section id="part2">
<h2>Finding the problem in part 2</h2>
<p>If you keep subtracting ICARUS, the last paragraph stays gibberish:</p>
<div class="eq" style="font-size:13px;white-space:pre-wrap">{E(p2_naive.split(chr(10))[0])} …</div>
<p>Three checks on those {n_p2} letters alone found the cause:</p>
<ol class="steps">
<li><b>The key is still 6 letters long.</b> Split the letters into columns for each trial period and average the index of coincidence.
Only periods 6, 12, 18 and 24 come close to English (0.066), at {lo6:.3f}–{hi6:.3f}. Every other period stays between {lo:.3f} and {hi:.3f}; random letters give 0.038.</li>
<li><b>Each column solves alone.</b> For each of the 6 columns, the Caesar shift that best matches English letter frequencies gives the key
<code>{solved_key.upper()}</code>. Subtracting it reads the paragraph cleanly.</li>
<li><b>SYAJGI is ICARUS negated.</b> Letter by letter, SYAJGI is minus ICARUS mod 26. Subtracting −ICARUS is the same as adding ICARUS.</li>
</ol>
<div class="ics" style="align-items:flex-start;margin-top:14px">
<table><tr><th class="n">period</th><th class="n">avg IC</th></tr>
{ic_html}
</table>
<table><tr><th class="n">period</th><th class="n">avg IC</th></tr>
{ic_html2}
</table>
<table><tr><th>ICARUS</th><th class="n">value</th><th class="n">negated mod 26</th><th>letter</th><th>solved key</th></tr>
{neg_rows}
</table>
</div>
</section>

<section id="interlinear">
<h2>Line by line</h2>
<p class="legend">Each PDF line is shown as ciphertext (grey), key letter under each letter, and plaintext (bold).
Key letters are <span style="color:var(--k1)">blue = subtracted</span> in part 1 and <span style="color:var(--k2)">orange = added</span> in part 2.</p>
<h3>Part 1</h3>
{interlinear(1)}
<h3>Part 2 (key added)</h3>
{interlinear(2)}
</section>

<section id="notes">
<h2>Notes</h2>
<ul class="notes">
<li><b>Credit.</b> The post's commenters found this first. <i>dan</i> (3 days before capture) wrote: “It's a vigenere cipher with codeword icarus,
i think something went wrong with the encryption of the last part but you can still do some manipulation to reveal the text.”
<i>MetalHeart</i> replied: “icarus are the bold letters.” This report confirms both points from the PDF alone and names the fault: when enciphering the last paragraph, the author subtracted the key where Vigenère adds it.</li>
<li><b>Typos are in the plaintext.</b> <i>instgators</i>, <i>ways ot make them</i>, <i>for thos who</i> and <i>enviornment</i> come out of the cipher as written.
The key letters stay in step before and after each one, so no letter was lost or added in enciphering. The author made these typos.</li>
<li><b>Line breaks.</b> The PDF lines are the browser's word-wrap plus the post's own paragraph breaks. Only paragraph breaks are used above.
Line 22 (<code>iuvywevlk.</code> → <code>radqueers.</code>) ends part 1.</li>
<li><b>Key restart.</b> Part 1 has {part1_letters:,} letters, which is a multiple of 6. So part 2 begins on key letter I whether the author restarted the key or let it run on.
The direction change suggests it was enciphered separately.</li>
</ul>
</section>

<section id="tool">
<h2>Try it</h2>
<div class="tool">
<textarea id="in">{ct_js}</textarea><br>
key <input id="key" value="icarus">
<button id="sub">Subtract key (Vigenère decrypt)</button><button id="add" class="alt">Add key (Vigenère encrypt)</button>
<div id="out" aria-live="polite"></div>
<p class="muted small">Only letters move, and only letters use up key letters. Use <i>Subtract</i> for lines 1–22.
For the last paragraph, paste lines 23–26 alone and use <i>Add</i>.</p>
</div>
</section>

<section id="source">
<h2>The post</h2>
<div class="twocol">
<figure><img src="images/ciphertext.png" alt="The enciphered block as posted"><figcaption>The enciphered block as it appears in the PDF (page 1 bottom, page 2 top). The three middle items are a bulleted list in the original.</figcaption></figure>
<div>
<figure><img src="images/post-top.png" alt="Readable opening of the post with bold letters"><figcaption>The readable opening of the post. Each of its six paragraphs has one bold letter.</figcaption></figure>
<figure style="margin-top:16px"><img src="images/comments-metalheart.png" alt="Comment: icarus are the bold letters"><figcaption>A comment thread under the post.</figcaption></figure>
</div>
</div>
</section>
</main>
<footer>Built by <code>build_report.py</code> from <code>ciphertext.txt</code> (text layer of the PDF). Image crops by <code>make_crops.py</code>.</footer>
<script>
function shift(t,k,sign){{k=k.toLowerCase().replace(/[^a-z]/g,'');if(!k)return t;let j=0,o='';
for(const ch of t){{const c=ch.charCodeAt(0);let b=c>=97&&c<=122?97:(c>=65&&c<=90?65:0);
if(!b){{o+=ch;continue}}const s=k.charCodeAt(j%k.length)-97;j++;o+=String.fromCharCode(((c-b+sign*s)%26+26)%26+b)}}return o}}
const $=id=>document.getElementById(id);
$('sub').onclick=()=>{{$('out').textContent=shift($('in').value,$('key').value,-1)}};
$('add').onclick=()=>{{$('out').textContent=shift($('in').value,$('key').value,+1)}};
</script>
</body>
</html>
"""
open("index.html", "w").write(PAGE)
print("wrote index.html;", part1_letters, "letters in part 1,", n_p2, "in part 2; solved key", solved_key)
