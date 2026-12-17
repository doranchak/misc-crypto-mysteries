#!/usr/bin/env python3
"""Build index.html from results/data.json + results/markdown_check.json.

    python3 -I work/solve.py
    /opt/homebrew/bin/python3.11 -I work/markdown_check.py
    python3 -I work/build_report.py
"""
import json, os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import solve  # noqa: E402

ROOT = os.path.dirname(HERE)
D = json.load(open(os.path.join(ROOT, "results", "data.json")))
MC = json.load(open(os.path.join(ROOT, "results", "markdown_check.json")))

SMART = "“”‘’"


def is_letter_sym(c):
    return c in solve.DEC or c in SMART


# ---- align posted ciphertext with the published story, line by line --------
ct_lines = D["ct"].split("\n")
st_lines = D["story"].split("\n")
assert len(ct_lines) == len(st_lines), (len(ct_lines), len(st_lines))

LINES = []          # per line: list of [kind, cipher, plain, italic]
n_missing = 0
for cl, sl in zip(ct_lines, st_lines):
    swords = re.findall(r"[a-z]+", sl.lower())
    wi = 0
    cells = []
    i = 0
    while i < len(cl):
        c = cl[i]
        if is_letter_sym(c):
            j = i
            while j < len(cl) and is_letter_sym(cl[j]):
                j += 1
            cw = cl[i:j]
            dec = solve.decode(cw)
            sw = swords[wi]; wi += 1
            a = b = 0
            while b < len(sw):
                if a < len(dec) and dec[a] == sw[b]:
                    cells.append(["L", cw[a], dec[a], 0]); a += 1; b += 1
                elif sw[b] == "g":
                    cells.append(["M", "*", "g", 0]); b += 1; n_missing += 1
                else:
                    raise SystemExit(f"mismatch {cw!r} {dec!r} {sw!r}")
            assert a == len(dec)
            i = j
        else:
            kind = "Q" if c == solve.QUOTE else "P"
            cells.append([kind, c, '"' if kind == "Q" else c, 0])
            i += 1
    assert wi == len(swords)
    # italic spans: between successive missing symbols of the same line
    inside = False
    for cell in cells:
        if cell[0] == "M":
            cell[3] = 1
            inside = not inside
        elif inside:
            cell[3] = 1
    assert not inside
    LINES.append(cells)
assert n_missing == MC["n_true"] - MC["n_post"] == 14

# ---- word statistics for the "how it was solved" section ------------------
cwords = re.findall("[" + re.escape("".join(solve.DEC) + SMART) + "]+", solve.fold_quotes(D["ct"]))
wc = collections.Counter(cwords)
stats = {w: wc[w] for w in ["8", "@", "5(3", "59", "8;&8;856", "&8;8;856"]}
top_words = [[w, solve.decode(w), n] for w, n in wc.most_common(12)]

payload = {
    "lines": LINES, "rows": solve.ROWS, "freq": D["freq"], "nsym": D["nsym"],
    "ct": D["ct"], "spans": MC["spans"],
}
js = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

ENGLISH = {"e": 12.70, "t": 9.06, "a": 8.17, "o": 7.51, "i": 6.97, "n": 6.75, "s": 6.33,
           "h": 6.09, "r": 5.99, "d": 4.25, "l": 4.03, "c": 2.78, "u": 2.76, "m": 2.41,
           "w": 2.36, "f": 2.23, "g": 2.02, "y": 1.97, "p": 1.93, "b": 1.49, "v": 0.98,
           "k": 0.77, "j": 0.15, "x": 0.15, "q": 0.10, "z": 0.07}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# frequency table rows
freq_rows = []
for sym, let, n in D["freq"]:
    pct = 100 * n / D["nsym"]
    freq_rows.append(
        f'<tr><td class="mono big">{esc(sym)}</td><td class="mono">{let.upper()}</td>'
        f'<td class="num">{n}</td><td class="num">{pct:.1f}%</td>'
        f'<td class="num muted">{ENGLISH[let]:.1f}%</td>'
        f'<td><span class="bar" style="width:{pct*14:.0f}px"></span></td></tr>')

# italic span table
span_rows = []
for k, s in enumerate(MC["spans"], 1):
    dec = solve.decode(s)
    span_rows.append(
        f'<tr><td class="num">{k}</td><td class="mono ctcell"><b class="gone">*</b>{esc(s if len(s) < 60 else s[:28] + " … " + s[-24:])}<b class="gone">*</b></td>'
        f'<td class="mono">g<i>{esc(dec if len(dec) < 60 else dec[:28] + " … " + dec[-24:])}</i>g</td></tr>')

# raw markdown with escapes highlighted
raw = json.load(open(os.path.join(ROOT, "src", "post_1ymdx26_decoders.json")))["data"][0]["selftext"]
raw_body = raw.split("\n\n", 1)[1]
raw_html = esc(raw_body)
raw_html = re.sub(r"(\[[^\]]*\]\(tel:[^)]*\))", r'<span class="esc">\1</span>', raw_html)
raw_html = re.sub(r"(\\[*&]|\\&amp;)", r'<span class="esc">\1</span>', raw_html)

story_html = "".join(f"<p>{esc(p)}</p>" for p in D["story"].split("\n"))

diff_rows = "".join(
    f'<tr><td class="mono">{esc(d["decoded"])}</td><td class="mono">{esc(d["story"])}</td></tr>'
    for d in D["diffs"])

STYLE = r"""
:root{--bg:#fafaf8;--fg:#1d1d1b;--muted:#666662;--line:#dcdcd4;--card:#fff;--accent:#0b6e4f;--accent-bg:#e3f3ec;
--warn:#a4400f;--warn-bg:#fbeadf;--spare:#efeee9;--ital:#6a3fb0;--ital-bg:#efe8fb;--key:#e9e9ec;--keyfg:#222;--grey:#8b8b93;
--mono:Menlo,Consolas,"DejaVu Sans Mono",ui-monospace,monospace}
@media (prefers-color-scheme:dark){:root{--bg:#17181a;--fg:#e8e8e3;--muted:#9c9c94;--line:#333537;--card:#1f2022;
--accent:#5fd1a2;--accent-bg:#173326;--warn:#f0a070;--warn-bg:#3a2416;--spare:#2a2b2d;--ital:#c3a6f5;--ital-bg:#2b2240;
--key:#2c2d31;--keyfg:#eee;--grey:#8f8f98}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1040px;margin:0 auto;padding:32px 20px 80px}
h1{font-size:1.6rem;margin:0 0 4px;line-height:1.25} h2{font-size:1.2rem;margin:44px 0 8px;padding-top:10px;border-top:1px solid var(--line)}
h3{font-size:1rem;margin:22px 0 6px} p{margin:8px 0} .sub{color:var(--muted);margin-bottom:18px}
code,.mono{font-family:var(--mono);font-size:.92em} a{color:var(--accent)}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:12px 0}
.answer{background:var(--accent-bg);border-color:var(--accent)}
.label{font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}
.pt{font-size:1.08rem;line-height:1.6}
pre.ct{font-family:var(--mono);font-size:.92rem;white-space:pre-wrap;word-break:break-word;margin:0;line-height:1.6}
.esc{background:var(--warn-bg);color:var(--warn);border-radius:3px}
.note{background:var(--warn-bg);border:1px solid var(--warn);border-radius:8px;padding:10px 14px;font-size:.93rem;margin:12px 0}
table{border-collapse:collapse;font-size:.9rem} th,td{border-bottom:1px solid var(--line);padding:4px 10px;text-align:left;vertical-align:top}
th{color:var(--muted);font-weight:600} td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
td.big{font-size:1.1rem;font-weight:700} .muted{color:var(--muted)}
.bar{display:inline-block;height:10px;background:var(--accent);border-radius:2px;vertical-align:middle}
ul,ol{margin:6px 0 6px 22px;padding:0} li{margin:4px 0} .small{font-size:.88rem;color:var(--muted)}
details{margin:8px 0} summary{cursor:pointer;color:var(--muted);font-size:.9rem}
nav.toc ol{columns:2 260px;column-gap:30px}
.gone{color:var(--warn)} td.ctcell{word-break:break-all} td i{color:var(--ital)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:14px} @media(max-width:760px){.two{grid-template-columns:1fr}}
/* keyboard */
.kb{display:inline-block;background:var(--spare);border-radius:12px;padding:10px 10px 6px;user-select:none}
.kr{display:flex;gap:6px;margin-bottom:6px} .kr.r2{padding-left:26px} .kr.r3{padding-left:60px}
.k{width:58px;height:58px;border-radius:8px;background:var(--key);color:var(--keyfg);position:relative;box-shadow:0 1px 0 rgba(0,0,0,.25);font-family:system-ui,-apple-system,sans-serif}
.k .s{position:absolute;top:4px;left:0;right:0;text-align:center;font-size:.95rem;color:var(--grey);font-family:var(--mono)}
.k .l{position:absolute;bottom:5px;left:0;right:0;text-align:center;font-size:1.3rem;font-weight:500}
.k .n{position:absolute;bottom:2px;right:5px;font-size:.58rem;color:var(--muted)}
.k.unused{opacity:.4} .k.punct{background:transparent;border:1px dashed var(--line);box-shadow:none}
.k.on{background:var(--accent);color:var(--bg)} .k.on .s{color:var(--bg);font-weight:700}
.kbnote{font-size:.85rem;color:var(--muted);margin-top:6px}
/* visualizer */
.vz-ctrl{display:flex;flex-wrap:wrap;gap:14px;align-items:center;margin:8px 0 10px;font-size:.9rem}
button{font:inherit;font-size:.88rem;padding:4px 12px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--fg);cursor:pointer}
button:hover{border-color:var(--accent)}
.explain{font-family:var(--mono);font-size:.9rem;min-height:2.2em;margin:6px 0 10px;padding:8px 12px;border-radius:6px;background:var(--spare)}
#vz{max-height:620px;overflow:auto;border:1px solid var(--line);border-radius:10px;padding:10px 12px;background:var(--card)}
.vl{display:flex;flex-wrap:wrap;align-items:flex-end;margin:0 0 12px;row-gap:8px}
.vl .ln{font-size:.65rem;color:var(--muted);width:100%;margin-bottom:-2px}
.w{display:inline-flex;margin-right:9px}
.c{display:inline-flex;flex-direction:column;align-items:center;min-width:15px;padding:0 1px;border-radius:3px;cursor:default;line-height:1.2}
.c .t{font-family:var(--mono);font-size:1.05rem;font-weight:700}
.c .b{font-family:var(--mono);font-size:.86rem;color:var(--accent)}
.c.P .t,.c.P .b{color:var(--muted);font-weight:400}
.c.Q .t{color:var(--warn)} .c.Q .b{color:var(--warn)}
.c.M .t{color:var(--warn);opacity:.9;text-decoration:line-through} .c.M .b{color:var(--warn);font-weight:700}
.hideM .c.M{display:none}
.showI .c.M .t{color:var(--warn)}
.showI .c.it{background:var(--ital-bg)} .showI .c.it .t{color:var(--ital)}
.plainOnly .c .t{display:none} .plainOnly .c .b{font-size:1rem}
.c.hl{outline:2px solid var(--accent)}
/* tool */
textarea{width:100%;min-height:130px;font-family:var(--mono);font-size:.95rem;padding:8px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--fg)}
.tool-btns{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0}
"""

HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>“I have a challenge”: solved (iPad keyboard flick-symbol cipher)</title>
<style>{STYLE}</style>
</head>
<body>
<main>
<h1>“I have a challenge”: solved (iPad keyboard flick-symbol cipher)</h1>
<div class="sub">r/Decoders post <a href="https://www.reddit.com/r/Decoders/comments/1ymdx26/i_have_a_challenge/">1ymdx26</a> by u/draconic_demon666, 16 Dec 2026, flair “Symbols”; same text cross-posted to <a href="https://www.reddit.com/r/Cipher/comments/1ymdy7y/i_have_a_challenge/">r/Cipher 1ymdy7y</a> 77 seconds later. Report written 16 Dec 2026.</div>

<div class="card answer">
  <div class="label">Solution</div>
  <p class="pt"><b>Each letter is swapped for the small grey symbol printed above it on the iPad on-screen keyboard</b>, the character you get by swiping down on that key (“key flicks”). So <code>1 2 3 … 0</code> = <code>Q W E … P</code>, <code>@ # $ &amp; * ( ) ' "</code> = <code>A S D F G H J K L</code>, and <code>% - + = / ; :</code> = <code>Z X C V B N M</code>. Spaces and <code>. , ? — …</code> are left as they are, and the story's quotation marks are written <code>}}</code>.</p>
  <p class="pt">The plaintext is the author's own short cosmic-horror story, which they had already posted in plain English as <a href="https://www.reddit.com/r/cosmichorror/comments/1qbb4a2/hi_first_cosmic_horror/">“Hi! First cosmic horror”</a> on r/cosmichorror (12 Jan 2026). It begins <i>“I look at my eye in the mirror. I try to look directly into it…”</i> and ends <i>“I now understand infinity.”</i> All 440 decoded words match that post.</p>
  <p class="pt">Thirteen of those words are missing a <b>g</b>, 14 letters in all (<i>lare, hiher, languae, sayin, et, eg, aain…</i>). The cause is Markdown: seven pairs of the G symbol <code>*</code> were read as italic markers and dropped. Rendering the correctly enciphered story as CommonMark reproduces the posted ciphertext character for character (<a href="#markdown">§6</a>).</p>
</div>

<nav class="toc card">
<div class="label">Contents</div>
<ol>
<li><a href="#post">The post</a></li>
<li><a href="#key">The key: iPad keyboard flick symbols</a></li>
<li><a href="#solve">How it was solved</a></li>
<li><a href="#freq">Symbol frequencies</a></li>
<li><a href="#viz">Visualizer (symbol over letter)</a></li>
<li><a href="#markdown">The 14 missing g's: Markdown italics</a></li>
<li><a href="#plaintext">Plaintext</a></li>
<li><a href="#transcription">Transcription (ciphertext)</a></li>
<li><a href="#tool">Encoder / decoder</a></li>
<li><a href="#files">Files</a></li>
<li><a href="#sources">Sources and people</a></li>
</ol>
</nav>

<h2 id="post">1. The post</h2>
<p>u/draconic_demon666 wrote (English intro, quoted as posted):</p>
<div class="card"><p>{esc(D["intro"])}</p></div>
<p>The ciphertext that follows has 25 lines and 1,704 letter symbols. No comments had been posted on either copy when the threads were archived (Arctic Shift, fetched 16 Dec 2026). After removing Reddit's Markdown escapes, the r/Decoders and r/Cipher copies are identical{"" if D["same_copy"] else " (NOT identical: check)"}. The only difference in the stored source is that Reddit auto-linked <code>546 59 63</code> (“try to ye”) as a phone number in the r/Decoders copy.</p>
<p>The same account had posted the story in plain English eleven months earlier: <a href="https://www.reddit.com/r/cosmichorror/comments/1qbb4a2/hi_first_cosmic_horror/">r/cosmichorror 1qbb4a2</a> (12 Jan 2026, “So this is my first attempt at writing cosmic horror! Tell me if you like it (I know it’s short)”), cross-posted to <a href="https://www.reddit.com/r/horrorstories/comments/1qdr72s/hi_first_cosmic_horror/">r/horrorstories 1qdr72s</a> on 15 Jan 2026.</p>

<h2 id="key">2. The key: iPad keyboard flick symbols</h2>
<p>Since iOS 11 the iPad's on-screen keyboard prints a second character in grey above each letter. Swiping down on the key (“key flick”) types that character instead of the letter (<a href="https://www.macrumors.com/how-to/ipad-flick-keyboard-ios-11">MacRumors</a>, <a href="https://www.imore.com/ipad/this-ipad-keyboard-trick-is-the-quickest-way-to-type-numbers-and-symbols-so-why-do-more-people-not-use-it">iMore</a>; Apple calls the setting <i>Enable Key Flicks</i>). Typing the whole story with flicks gives this ciphertext exactly. Hover over a key to see how many times it occurs.</p>
<div class="kb" id="kb"></div>
<div class="kbnote">Grey = cipher symbol, black = plain letter, small number = occurrences in the post. <b>J</b> and <b>X</b> never occur in the story; <b>Q</b> (<i>quasars</i>) and <b>Z</b> (<i>ooze</i>) occur once each. The comma and full-stop keys flick to <code>!</code> and <code>?</code>; the story's punctuation was typed normally.</div>
<h3>Two side effects of typing on iOS</h3>
<ul>
<li><b>Smart quotes.</b> The L symbol <code>"</code> and the K symbol <code>'</code> were changed into curly quotes by iOS Smart Punctuation, which picks the direction from the neighbouring characters: L appears as <code>“</code> ×{D["smart"].get("U+201C",0)} and <code>”</code> ×{D["smart"].get("U+201D",0)} (78 L's in all), K as <code>’</code> ×{D["smart"].get("U+2019",0)} and <code>‘</code> ×{D["smart"].get("U+2018",0)} (25 K's). Both curly forms of each decode the same way.</li>
<li><b>Quotation marks.</b> Because <code>"</code> already means L, the story's dialogue quotes are written <code>}}</code> ({D["qcount"]} times, used for both opening and closing).</li>
</ul>
<table>
<tr><th>Plain</th>{"".join(f'<th class="mono">{l.upper()}</th>' for l in "abcdefghijklm")}</tr>
<tr><th>Cipher</th>{"".join(f'<td class="mono big">{esc(solve.ENC[l])}</td>' for l in "abcdefghijklm")}</tr>
<tr><th>Plain</th>{"".join(f'<th class="mono">{l.upper()}</th>' for l in "nopqrstuvwxyz")}</tr>
<tr><th>Cipher</th>{"".join(f'<td class="mono big">{esc(solve.ENC[l])}</td>' for l in "nopqrstuvwxyz")}</tr>
</table>
<p class="small">Plus <code>"</code> (quotation mark) → <code>}}</code>. All other characters are unchanged.</p>

<h2 id="solve">3. How it was solved</h2>
<ol>
<li><b>Inventory.</b> Spaces and <code>. , ? — …</code> look like real punctuation, and between them sit 24 different symbols (all ten digits, <code>@ # $ &amp; * ( + / = : ; %</code>, and curly <code>“ ” ’ ‘</code>). With word breaks kept and only 24 symbols, this looks like a simple substitution with word divisions.</li>
<li><b>Short words.</b> The one-symbol word <code>8</code> occurs {stats["8"]} times and <code>@</code> occurs {stats["@"]} times, so they are I and A. The commonest three-symbol word <code>5(3</code> (×{stats["5(3"]}) is THE, and <code>59</code> (×{stats["59"]}) is TO. One eight-symbol word, <code>8;&amp;8;856</code>, recurs {stats["8;&8;856"]} times with the letter pattern 1-2-3-1-2-1-4-5, which fits INFINITY.</li>
<li><b>The pattern.</b> These give I=8, T=5, E=3, O=9, Y=6, N=;, F=&amp;. The digits follow the keyboard's top letter row: Q W <b>E</b> R <b>T</b> <b>Y</b> U <b>I</b> <b>O</b> P = 1 2 <b>3</b> 4 <b>5</b> <b>6</b> 7 <b>8</b> <b>9</b> 0. That points to a keyboard. The punctuation for the other two rows (<code>@ # $ &amp; * ( ) ' "</code> / <code>% - + = / ; :</code>) is the grey second legend on the iPad keyboard's ASDFGHJKL and ZXCVBNM keys, which fits A=@ and F=&amp;.</li>
<li><b>Read and check.</b> The full key decodes everything at once. A search of the author's post history found the plain-English story, and the decoded words match it one for one. The only differences are the missing g's (<a href="#markdown">§6</a>).</li>
</ol>
<details><summary>Twelve commonest cipher words</summary>
<table><tr><th>Cipher word</th><th>Plain</th><th class="num">Count</th></tr>
{"".join(f'<tr><td class="mono">{esc(w)}</td><td class="mono">{esc(p)}</td><td class="num">{n}</td></tr>' for w, p, n in top_words)}
</table></details>

<h2 id="freq">4. Symbol frequencies</h2>
<p>{D["nsym"]} letter symbols (curly quotes folded to <code>"</code> and <code>'</code>). The counts follow ordinary English, which is what a simple substitution leaves behind.</p>
<table>
<tr><th>Symbol</th><th>Letter</th><th class="num">Count</th><th class="num">Share</th><th class="num">English</th><th></th></tr>
{"".join(freq_rows)}
</table>

<h2 id="viz">5. Visualizer (symbol over letter)</h2>
<p>Each cell shows the posted symbol on top and the letter below. Hover or tap a cell to light its key. Missing g's are shown as red struck-through <code>*</code> cells. Shaded stretches are the parts Markdown would have put in italics.</p>
<div class="vz-ctrl">
<label><input type="checkbox" id="optM" checked> show the 14 missing g's</label>
<label><input type="checkbox" id="optI" checked> shade the italic spans</label>
<label><input type="checkbox" id="optP"> plaintext only</label>
</div>
<div class="kb" id="kb2"></div>
<div class="explain" id="explain">Hover over a symbol.</div>
<div id="vz"></div>

<h2 id="markdown">6. The 14 missing g's: Markdown italics</h2>
<p>The correct encipherment of the story has {MC["n_true"]} G symbols (<code>*</code>), but the post has only {MC["n_post"]}. Every missing one belongs to a pair in the same line, and the two members of each pair are adjacent among the line's g's. In Markdown, <code>*text*</code> means <i>text</i>, so a pair of asterisks disappears and the text between them turns italic.</p>
<p><b>Test.</b> <code>work/markdown_check.py</code> enciphers the plain-English story, renders it with a CommonMark parser (markdown-it-py, one paragraph per line), and keeps only the visible text. The result is <b>identical, character for character, to the posted ciphertext</b>. (When the lines are joined into one paragraph, the result is different, so the line breaks matter.) The seven italic spans it produces:</p>
<table>
<tr><th>#</th><th>Cipher text between the eaten asterisks</th><th>Decoded (g … g)</th></tr>
{"".join(span_rows)}
</table>
<p>CommonMark's flanking rules decide which asterisks can pair. An asterisk between two letter-symbols, as in <code>“@4*3</code> (<i>large</i>), can open or close an emphasis span. One followed by a space or a bracket, as in <code>8;*</code> (<i>everything</i>) or <code>(8*(34</code> (<i>higher</i>), can only close a span that is already open. That is why 20 asterisks survived while 14 vanished. Reddit's editor later escaped the survivors as <code>\\*</code>, which is how they appear in the stored post source.</p>
<p class="small">The stored source contains no italic markers, so the italics were probably lost before posting, for example when the text was copied from a rendered Markdown preview. The plain-English original has every g, and so does the decoded text once the 14 are restored.</p>
<details><summary>Decoded words that differ from the published story (all missing g)</summary>
<table><tr><th>Decoded</th><th>Story</th></tr>{diff_rows}</table></details>

<h2 id="plaintext">7. Plaintext</h2>
<p>This is the story as the author published it on r/cosmichorror (capitals restored; the keyboard cipher has no case). Decoding the post gives exactly these words, apart from the 14 g's in §6.</p>
<div class="card pt">{story_html}</div>
<p class="small">Story © u/draconic_demon666, quoted here as the solution to their public decoding challenge.</p>

<h2 id="transcription">8. Transcription (ciphertext)</h2>
<p>Cleaned text: Reddit Markdown escapes removed, curly quotes kept as posted. Also in <a href="results/ciphertext_transcription.txt">results/ciphertext_transcription.txt</a>.</p>
<div class="card"><pre class="ct">{esc(D["ct"])}</pre></div>
<details><summary>Raw Markdown source as stored by Reddit (escapes and phone-number auto-link highlighted)</summary>
<div class="card"><pre class="ct">{raw_html}</pre></div></details>

<h2 id="tool">9. Encoder / decoder</h2>
<p>Encoding lower-cases the text, replaces each letter with its iPad flick symbol, and writes <code>"</code> as <code>}}</code>. Decoding folds curly quotes and removes Markdown backslashes first. Tick the box to escape <code>*</code> as <code>\\*</code> before posting to Reddit, so your G's survive.</p>
<textarea id="tin" spellcheck="false"></textarea>
<div class="tool-btns">
<button id="bEnc">Encode ↓</button><button id="bDec">Decode ↓</button>
<button id="bLoad">Load the posted ciphertext</button>
<label><input type="checkbox" id="optEsc"> escape * for Reddit</label>
</div>
<textarea id="tout" spellcheck="false" readonly></textarea>

<h2 id="files">10. Files</h2>
<ul>
<li><a href="results/plaintext_decoded.txt">results/plaintext_decoded.txt</a>: straight decode of the post (lower case, g's missing as posted)</li>
<li><a href="results/ciphertext_transcription.txt">results/ciphertext_transcription.txt</a>: cleaned ciphertext</li>
<li><a href="results/key.txt">results/key.txt</a>: key table</li>
<li><a href="results/symbol_frequencies.txt">results/symbol_frequencies.txt</a>: symbol counts</li>
<li><a href="results/comparison_with_published_story.txt">results/comparison_with_published_story.txt</a>: word-by-word comparison with the r/cosmichorror post</li>
<li><a href="results/markdown_italics_check.txt">results/markdown_italics_check.txt</a>: CommonMark render test</li>
<li><a href="work/solve.py">work/solve.py</a> (decode, encode, stats), <a href="work/markdown_check.py">work/markdown_check.py</a> (italics test, needs markdown-it-py), <a href="work/build_report.py">work/build_report.py</a> (this page)</li>
<li><a href="img/ipad_flick_key.png">img/ipad_flick_key.png</a>: picture of the key (made by <a href="work/make_key_image.py">work/make_key_image.py</a>)</li>
<li><a href="src/">src/</a>: archived post and comment JSON (r/Decoders, r/Cipher, r/cosmichorror, r/horrorstories) from Arctic Shift</li>
</ul>

<h2 id="sources">11. Sources and people</h2>
<ul>
<li>u/draconic_demon666: author of the story and the cipher. <a href="https://www.reddit.com/r/Decoders/comments/1ymdx26/i_have_a_challenge/">r/Decoders 1ymdx26</a>, <a href="https://www.reddit.com/r/Cipher/comments/1ymdy7y/i_have_a_challenge/">r/Cipher 1ymdy7y</a> (both 16 Dec 2026).</li>
<li>Plain-English story: <a href="https://www.reddit.com/r/cosmichorror/comments/1qbb4a2/hi_first_cosmic_horror/">r/cosmichorror 1qbb4a2</a> (12 Jan 2026) and <a href="https://www.reddit.com/r/horrorstories/comments/1qdr72s/hi_first_cosmic_horror/">r/horrorstories 1qdr72s</a> (15 Jan 2026). u/Alive_Pollution4245 left the two comments on the r/cosmichorror post.</li>
<li>Reddit archive: <a href="https://arctic-shift.photon-reddit.com">Arctic Shift</a> API (posts/ids, comments/search, posts/search?author=).</li>
<li>iPad key flicks: <a href="https://www.macrumors.com/how-to/ipad-flick-keyboard-ios-11">MacRumors, “How to Use the iPad's Nifty Flick Keyboard Feature”</a>; <a href="https://www.imore.com/ipad/this-ipad-keyboard-trick-is-the-quickest-way-to-type-numbers-and-symbols-so-why-do-more-people-not-use-it">iMore</a>; <a href="https://support.apple.com/guide/ipad/type-with-the-onscreen-keyboard-ipad997da459/15.0/ipados">Apple iPad User Guide, “Type with the onscreen keyboard”</a>.</li>
<li>Markdown: <a href="https://spec.commonmark.org/0.31.2/#emphasis-and-strong-emphasis">CommonMark spec, emphasis and flanking rules</a>; <a href="https://github.com/executablebooks/markdown-it-py">markdown-it-py</a>.</li>
</ul>
</main>

<script>
const DATA = {js};
const ENC = {{}}, DEC = {{}};
DATA.rows.forEach(([ls, ss]) => [...ls].forEach((l, i) => {{ ENC[l] = ss[i]; DEC[ss[i]] = l; }}));
const COUNT = {{}}; DATA.freq.forEach(([s, l, n]) => COUNT[l] = n);

function buildKB(el, withCounts) {{
  const extra = [[], [], [[",", "!"], [".", "?"]]];
  DATA.rows.forEach(([ls, ss], r) => {{
    const row = document.createElement("div"); row.className = "kr r" + (r + 1);
    [...ls].forEach((l, i) => {{
      const k = document.createElement("div");
      k.className = "k" + (COUNT[l] ? "" : " unused"); k.dataset.l = l;
      k.innerHTML = `<span class="s"></span><span class="l">${{l}}</span>` + (withCounts ? `<span class="n">${{COUNT[l] || 0}}</span>` : "");
      k.querySelector(".s").textContent = ss[i];
      k.title = `${{l.toUpperCase()}} → ${{ss[i]}}  (${{COUNT[l] || 0}}×)`;
      row.appendChild(k);
    }});
    extra[r].forEach(([l, s]) => {{
      const k = document.createElement("div"); k.className = "k punct";
      k.innerHTML = `<span class="s">${{s}}</span><span class="l">${{l}}</span>`; row.appendChild(k);
    }});
    el.appendChild(row);
  }});
}}
buildKB(document.getElementById("kb"), true);
buildKB(document.getElementById("kb2"), false);

function light(letter) {{
  document.querySelectorAll("#kb2 .k").forEach(k => k.classList.toggle("on", k.dataset.l === letter));
}}

// visualizer
const vz = document.getElementById("vz"), ex = document.getElementById("explain");
DATA.lines.forEach((cells, li) => {{
  const line = document.createElement("div"); line.className = "vl";
  const ln = document.createElement("div"); ln.className = "ln"; ln.textContent = "line " + (li + 1); line.appendChild(ln);
  let word = null;
  const flush = () => {{ if (word) {{ line.appendChild(word); word = null; }} }};
  cells.forEach(([kind, c, p, it]) => {{
    if (kind === "P" && c === " ") {{ flush(); return; }}
    if (!word) {{ word = document.createElement("span"); word.className = "w"; }}
    const s = document.createElement("span");
    s.className = "c " + kind + (it ? " it" : "");
    s.innerHTML = '<span class="t"></span><span class="b"></span>';
    s.querySelector(".t").textContent = c; s.querySelector(".b").textContent = p;
    s.addEventListener("mouseenter", () => {{
      document.querySelectorAll(".c.hl").forEach(x => x.classList.remove("hl")); s.classList.add("hl");
      if (kind === "L") {{
        light(p);
        ex.textContent = `${{c}}  = flick symbol on the ${{p.toUpperCase()}} key → ${{p}}` + (/[“”‘’]/.test(c) ? "   (curly quote made by iOS Smart Punctuation)" : "") + (it ? "   [inside an italic span]" : "");
      }} else if (kind === "M") {{
        light("g");
        ex.textContent = `*  missing: the G symbol here was taken as a Markdown italic marker and vanished (story has “g”)`;
      }} else if (kind === "Q") {{
        light(null); ex.textContent = `}}  = quotation mark (the story's “ ”)`;
      }} else {{ light(null); ex.textContent = `${{c}}  = punctuation, unchanged`; }}
    }});
    word.appendChild(s);
  }});
  flush();
  vz.appendChild(line);
}});
const sync = () => {{
  vz.classList.toggle("hideM", !document.getElementById("optM").checked);
  vz.classList.toggle("showI", document.getElementById("optI").checked);
  vz.classList.toggle("plainOnly", document.getElementById("optP").checked);
}};
["optM", "optI", "optP"].forEach(id => document.getElementById(id).addEventListener("change", sync)); sync();

// encoder / decoder
function encode(t, escStar) {{
  let out = "";
  for (const ch of t.toLowerCase()) {{
    if (ENC[ch] !== undefined) out += (escStar && ENC[ch] === "*") ? "\\\\*" : ENC[ch];
    else if (ch === '"' || ch === "\\u201c" || ch === "\\u201d") out += "}}";
    else out += ch;
  }}
  return out;
}}
function decode(t) {{
  t = t.replace(/\\[([^\\]]*)\\]\\(tel:[^)]*\\)/g, "$1").replace(/\\\\(.)/g, "$1")
       .replace(/[\\u201c\\u201d]/g, '"').replace(/[\\u2018\\u2019]/g, "'");
  let out = "";
  for (const ch of t) out += DEC[ch] !== undefined ? DEC[ch] : (ch === "}}" ? '"' : ch);
  return out;
}}
const tin = document.getElementById("tin"), tout = document.getElementById("tout");
tin.value = "I look at my eye in the mirror.";
document.getElementById("bEnc").onclick = () => tout.value = encode(tin.value, document.getElementById("optEsc").checked);
document.getElementById("bDec").onclick = () => tout.value = decode(tin.value);
document.getElementById("bLoad").onclick = () => {{ tin.value = DATA.ct; tout.value = decode(DATA.ct); }};
tout.value = encode(tin.value, false);
</script>
</body>
</html>
"""

with open(os.path.join(ROOT, "index.html"), "w") as f:
    f.write(HTML)
print("wrote index.html", len(HTML), "bytes;", sum(len(l) for l in LINES), "cells;", n_missing, "missing g")
print("stats", stats)
