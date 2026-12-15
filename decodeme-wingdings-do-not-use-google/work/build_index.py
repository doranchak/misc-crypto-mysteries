#!/usr/bin/env python3
"""Build ../index.html for r/DecodeMe 9qr34k from src/ and results/ (run decode.py and
make_figures.py first).  Relative paths only."""
import datetime
import html
import json
import os
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "src")
RES = os.path.join(ROOT, "results")

post = json.load(open(os.path.join(SRC, "pullpush-post-9qr34k.json"), encoding="utf-8"))["data"][0]
comments = json.load(open(os.path.join(SRC, "arctic-shift-comments-9qr34k.json"), encoding="utf-8"))["data"]
comments.sort(key=lambda c: c["created_utc"])
cmap = json.load(open(os.path.join(RES, "charmap.json"), encoding="utf-8"))
CT = post["selftext"]
PLAIN = "lol this is easy"
VS = "︎"
E = html.escape


def utc(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def cp(s):
    return " ".join("U+%04X" % ord(c) for c in s)


def uname(c):
    return unicodedata.name(c, "?")


POST_URL = "https://www.reddit.com/r/DecodeMe/comments/9qr34k/should_be_pretty_easy_do_not_use_google/"
CURL = "https://www.reddit.com/r/DecodeMe/comments/9qr34k/comment/%s/"
LJ = "https://lingojam.com/WingdingsTranslator"
LJWB = "https://web.archive.org/web/20181130121950/https://lingojam.com/WingdingsTranslator"
AS_POST = "https://arctic-shift.photon-reddit.com/api/posts/ids?ids=9qr34k"
AS_COM = "https://arctic-shift.photon-reddit.com/api/comments/search?link_id=9qr34k&limit=100"
PP_POST = "https://api.pullpush.io/reddit/search/submission/?ids=9qr34k"

glyphs = [c for c in CT if c not in (" ", VS)]
letters = PLAIN.replace(" ", "")
g2l = {}
for g, l in zip(glyphs, letters):
    g2l.setdefault(g, l)
distinct = list(dict.fromkeys(glyphs))
counts = {g: glyphs.count(g) for g in distinct}

# ---------------------------------------------------------------- pieces
comment_rows = []
role = {
    "e8bycdn": "", "e8byd9h": "OP", "e8bye4y": "", "e8byf4b": "OP hint", "e8c28yu": "", "e8d8mq9": "OP hint",
    "e8pbjew": "<b>first solver</b> (plaintext hidden in the sentence, font named)",
    "e90gmb8": "joke answer", "e90gx6g": "OP", "e90tsik": "", "e950nwm": "",
    "e9f91uy": "OP confirms u/DeadSpeaker", "e9u6nfk": "<b>explicit solution</b>",
    "e9u93x4": "OP confirms", "ee146ov": "",
}
for c in comments:
    cls = ' class="hl"' if c["id"] in ("e8pbjew", "e9u6nfk", "e9f91uy", "e9u93x4") else ""
    comment_rows.append(
        "<tr%s><td class=m>%s</td><td><a href=\"https://www.reddit.com/user/%s\">u/%s</a></td>"
        "<td class=m><a href=\"%s\">%s</a></td><td class=m>%s</td><td>%s</td><td>%s</td></tr>" % (
            cls, utc(c["created_utc"]), E(c["author"]), E(c["author"]), CURL % c["id"], c["id"],
            E(c["parent_id"]), E(c["body"]).replace("\n", "<br>"), role.get(c["id"], "")))

cp_rows = []
i = 0
pos = 0
for ch in CT:
    if ch == VS:
        continue
    if ch == " ":
        cp_rows.append("<tr class=sp><td class=r>%d</td><td class=g></td><td class=m>U+0020</td><td>SPACE</td><td class=m>(space)</td></tr>" % (pos + 1))
    else:
        cp_rows.append("<tr><td class=r>%d</td><td class=g>%s&#xFE0E;</td><td class=m>U+%04X + U+FE0E</td><td>%s</td><td class=big>%s</td></tr>" % (
            pos + 1, E(ch), ord(ch), uname(ch), g2l[ch]))
    pos += 1

used_rows = []
for g in sorted(distinct, key=lambda g: g2l[g]):
    used_rows.append("<tr><td class=g>%s&#xFE0E;</td><td class=m>U+%04X</td><td>%s</td><td class=big>%s</td><td class=r>%d</td></tr>" % (
        E(g), ord(g), uname(g), g2l[g], counts[g]))
l2g_rows = []
for l in sorted(set(letters)):
    gs = [g for g in distinct if g2l[g] == l]
    l2g_rows.append("<tr><td class=big>%s</td><td class=g>%s</td><td class=m>%s</td></tr>" % (
        l, " ".join(E(g) + "&#xFE0E;" for g in gs), " ".join("U+%04X" % ord(g) for g in gs)))


def keybyte(k):
    """Windows-1252 byte the translator key stands for (Wingdings is an 8-bit font)."""
    try:
        return k.encode("cp1252")[0]
    except UnicodeEncodeError:
        return ord(k) if ord(k) < 256 else 0


def full_rows(keys):
    out = []
    for k in keys:
        v = cmap[k]
        base = v.replace(VS, "")
        used = k in set(letters)
        out.append("<tr%s><td class=m>%s</td><td class=m>0x%02X</td><td class=g>%s</td><td class=m>%s%s</td><td>%s</td></tr>" % (
            ' class="hl"' if used else "",
            "(space)" if k == " " else E(k), keybyte(k),
            E(v), cp(base), " + FE0E" if v.endswith(VS) else "", E(" / ".join(uname(c) for c in base))))
    return "\n".join(out)


ascii_keys = [k for k in cmap if 0x20 < ord(k) < 0x7F]
ascii_keys.sort(key=ord)
other_keys = sorted((k for k in cmap if not (0x20 < ord(k) < 0x7F)), key=keybyte)
# value -> keys for the reverse table (shows the placeholder collision)
rev = {}
for k, v in cmap.items():
    rev.setdefault(v, []).append(k)
coll = sorted(((v, ks) for v, ks in rev.items() if len(ks) > 1), key=lambda t: -len(t[1]))
coll_html = "; ".join("%s&#xFE0E; (%s) is the output of %d keys: %s" % (
    E(v.replace(VS, "")), cp(v.replace(VS, "")), len(ks),
    ", ".join(["<code>%s</code>" % E(k) for k in ks if keybyte(k) < 0x80]
              + ["%d keys in the 0x80&ndash;0xFF range" % sum(1 for k in ks if keybyte(k) >= 0x80)]))
    for v, ks in coll)

viz = []
palette = ["k0", "k1", "k2", "k3", "k4", "k5", "k6", "k7", "k8"]
cls_of = {g: palette[i % len(palette)] for i, g in enumerate(distinct)}
for word_ct, word_pt in zip(CT.split(" "), PLAIN.split(" ")):
    gs = [c for c in word_ct if c != VS]
    cells = "".join('<span class="cell %s" data-g="%04X" title="U+%04X %s &rarr; %s"><span class=cg>%s&#xFE0E;</span><span class=cp>%s</span></span>' % (
        cls_of[g], ord(g), ord(g), uname(g), p, E(g), p) for g, p in zip(gs, word_pt))
    viz.append('<span class=word>%s</span>' % cells)
viz_html = '<span class=wgap></span>'.join(viz)

glyph_match = open(os.path.join(RES, "glyph_match.txt"), encoding="utf-8").read()
decode_txt = open(os.path.join(RES, "decode.txt"), encoding="utf-8").read()

charmap_js = json.dumps(cmap, ensure_ascii=True)

# ---------------------------------------------------------------- page
page = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>&ldquo;Should be pretty easy.. DO NOT USE GOOGLE&rdquo; (r/DecodeMe 9qr34k): Wingdings look-alikes = &ldquo;lol this is easy&rdquo;</title>
<style>
  :root {
    --bg:#fafaf8; --fg:#1d1d1b; --muted:#6b6b66; --line:#dcdcd4; --card:#fff;
    --accent:#0b6e4f; --accent-bg:#e3f3ec; --warn:#a4400f; --warn-bg:#fbeadf; --hl:#fff4c9;
    --k0:#f6d7c3; --k1:#cfe3f7; --k2:#d6efd0; --k3:#eedaf3; --k4:#f8ecbd; --k5:#d3ece9; --k6:#f3d3dc; --k7:#e2e2f8; --k8:#e9f0c9;
    --mono: ui-monospace,"SF Mono",Menlo,Consolas,monospace;
    --sym: "Segoe UI Symbol","Apple Symbols","STIX Two Math","Noto Sans Symbols","Noto Sans Symbols 2","DejaVu Sans",sans-serif;
  }
  @media (prefers-color-scheme: dark) {
    :root { --bg:#17181a; --fg:#e8e8e3; --muted:#9a9a92; --line:#333537; --card:#1f2022;
      --accent:#5fd1a2; --accent-bg:#173326; --warn:#f0a070; --warn-bg:#3a2416; --hl:#3a3418;
      --k0:#4a2e1e; --k1:#1e3550; --k2:#233f22; --k3:#3e2647; --k4:#463c17; --k5:#1d3d3a; --k6:#4a2230; --k7:#2a2a4a; --k8:#363d18; }
    img.fig { background:#fff; }
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
  main{max-width:1000px;margin:0 auto;padding:32px 20px 80px}
  h1{font-size:1.6rem;margin:0 0 4px}
  h2{font-size:1.15rem;margin:40px 0 8px;padding-top:8px;border-top:1px solid var(--line)}
  h3{font-size:1rem;margin:22px 0 6px}
  p{margin:8px 0} .sub{color:var(--muted);margin-bottom:16px}
  code,.mono{font-family:var(--mono);font-size:.92em}
  .card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:12px 0}
  .answer{background:var(--accent-bg);border-color:var(--accent)}
  .label{font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}
  .ctbig{font-family:var(--sym);font-size:2rem;letter-spacing:.08em;line-height:1.3}
  .pt{font-weight:700;font-size:1.6rem;margin:4px 0 0;letter-spacing:.04em}
  .note{background:var(--warn-bg);border:1px solid var(--warn);border-radius:8px;padding:10px 14px;font-size:.93rem;margin:12px 0}
  table{border-collapse:collapse;width:100%;font-size:.88rem}
  th,td{border-bottom:1px solid var(--line);padding:5px 8px;text-align:left;vertical-align:top}
  th{color:var(--muted);font-weight:600}
  td.m,th.m{font-family:var(--mono);white-space:nowrap}
  td.r,th.r{text-align:right}
  td.big{font-weight:700;font-size:1.05rem;font-family:var(--mono)}
  td.g{font-family:var(--sym);font-size:1.5rem;line-height:1.2;white-space:nowrap}
  tr.hl td{background:var(--hl)}
  tr.sp td{color:var(--muted)}
  a{color:var(--accent)}
  ul,ol{margin:6px 0 6px 22px;padding:0} li{margin:3px 0}
  img.fig{max-width:100%;border:1px solid var(--line);border-radius:8px;margin:8px 0}
  pre{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px;overflow-x:auto;font-size:.8rem;line-height:1.45}
  .toc ol{columns:2;column-gap:28px}
  @media (max-width:640px){ .toc ol{columns:1} }
  /* visualizer */
  .viz{display:flex;flex-wrap:wrap;align-items:flex-end;gap:4px;margin:10px 0}
  .word{display:inline-flex;gap:4px}
  .wgap{display:inline-block;width:26px}
  .cell{display:inline-flex;flex-direction:column;align-items:center;border-radius:6px;padding:4px 6px;min-width:46px;cursor:pointer;border:2px solid transparent}
  .cell .cg{font-family:var(--sym);font-size:2rem;line-height:1.15}
  .cell .cp{font-family:var(--mono);font-weight:700;font-size:1.1rem}
  .cell.on{border-color:var(--fg)}
  .k0{background:var(--k0)} .k1{background:var(--k1)} .k2{background:var(--k2)} .k3{background:var(--k3)} .k4{background:var(--k4)}
  .k5{background:var(--k5)} .k6{background:var(--k6)} .k7{background:var(--k7)} .k8{background:var(--k8)}
  textarea{width:100%;min-height:80px;font:1rem var(--mono);padding:8px;border-radius:8px;border:1px solid var(--line);background:var(--card);color:var(--fg)}
  textarea.sym{font-family:var(--sym);font-size:1.4rem}
  button{font:inherit;padding:5px 12px;border-radius:999px;border:1px solid var(--accent);background:var(--card);color:var(--fg);cursor:pointer;margin:4px 6px 4px 0}
  .out{font-family:var(--mono);background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 10px;min-height:2.2em;word-break:break-word}
  .out.sym{font-family:var(--sym);font-size:1.4rem}
</style>
</head>
<body>
<main>
<h1>&ldquo;Should be pretty easy.. DO NOT USE GOOGLE&rdquo;</h1>
<div class="sub">r/DecodeMe post <a href="__POST_URL__">9qr34k</a> by u/CmoneyPlayz, 23&nbsp;October&nbsp;2018 &middot; report compiled 2026-12-15</div>

<div class="card answer">
  <div class="label">Verdict: solved (by the thread in 2018; verified here byte for byte)</div>
  <div class="ctbig">__CT_DISPLAY__</div>
  <div class="pt">lol this is easy</div>
  <p>The post is lowercase text typed through the <b>LingoJam &ldquo;Wingdings Translator&rdquo;</b>, which swaps each keyboard key for the Unicode look-alike of its
  <b>Microsoft Wingdings</b> glyph (plus an invisible text-style selector U+FE0E after each symbol). Read back through the Wingdings chart, its 13 symbols (9 distinct) spell
  <b>&ldquo;lol this is easy&rdquo;</b>. u/DeadSpeaker solved it first (30&nbsp;Oct&nbsp;2018), hiding the answer in their comment and naming &ldquo;wingding&rdquo;;
  u/3D-Printed posted the plain translation on 16&nbsp;Nov&nbsp;2018; OP u/CmoneyPlayz confirmed both. Re-encoding &ldquo;lol this is easy&rdquo; with the 2018 Wayback copy of the
  translator reproduces the post&rsquo;s 29 code points exactly.</p>
</div>

<nav class="card toc"><div class="label">Contents</div>
<ol>
  <li><a href="#post">The post</a></li>
  <li><a href="#thread">Thread, solvers &amp; credits</a></li>
  <li><a href="#transcription">Transcription (code points)</a></li>
  <li><a href="#viz">Visualizer</a></li>
  <li><a href="#method">How it reads as Wingdings</a></li>
  <li><a href="#key">Key tables</a></li>
  <li><a href="#verify">Verification</a></li>
  <li><a href="#tool">Encoder / decoder</a></li>
  <li><a href="#op">OP&rsquo;s other activity; &ldquo;do not use Google&rdquo;</a></li>
  <li><a href="#files">Files</a></li>
  <li><a href="#sources">Sources</a></li>
</ol></nav>

<h2 id="post">1. The post</h2>
<table>
<tr><th>Subreddit / id</th><td>r/DecodeMe &middot; <code>9qr34k</code> &middot; <a href="__POST_URL__">reddit link</a> (Reddit blocks scripted fetches; record taken from <a href="__PP_POST__">PullPush</a>; Arctic Shift <a href="__AS_POST__">posts/ids</a> timed out at fetch time, its comment endpoint worked)</td></tr>
<tr><th>Author</th><td><a href="https://www.reddit.com/user/CmoneyPlayz">u/CmoneyPlayz</a></td></tr>
<tr><th>Posted</th><td>__POST_TIME__ (score 3, 14 comments when archived on 2018-11-19, not edited)</td></tr>
<tr><th>Title</th><td>Should be pretty easy.. DO NOT USE GOOGLE</td></tr>
<tr><th>Body (selftext)</th><td><span class="ctbig">__CT_DISPLAY__</span><br><span class="mono">__CT_CP__</span></td></tr>
<tr><th>Attachments</th><td>none: self post (<code>is_self: true</code>, no images or links); the whole puzzle is the 29-code-point body</td></tr>
</table>

<h2 id="thread">2. Thread, solvers &amp; credits</h2>
<p>All 15 archived comments (Arctic Shift <a href="__AS_COM__">comments/search</a>; times UTC). Rows in yellow carry the solution or OP&rsquo;s confirmation.</p>
<table>
<tr><th>time</th><th>author</th><th>id</th><th>parent</th><th>comment</th><th>role</th></tr>
__COMMENT_ROWS__
</table>
<ul>
  <li><b>u/DeadSpeaker</b> (comment <a href="https://www.reddit.com/r/DecodeMe/comments/9qr34k/comment/e8pbjew/">e8pbjew</a>, signed &ldquo;CJA&rdquo;) solved it first: &ldquo;&hellip; but <i>lol was this easy</i> &hellip; this <i>wingding</i> of a thing&rdquo; names the font and echoes the plaintext without spoiling it.
      OP replied &ldquo;Your the only one here with braincells left.&rdquo;</li>
  <li><b>u/3D-Printed</b> (<a href="https://www.reddit.com/r/DecodeMe/comments/9qr34k/comment/e9u6nfk/">e9u6nfk</a>) gave the explicit reading &ldquo;(lol this is easy)&rdquo;; OP: &ldquo;Yeah.. idk how no one got this..&rdquo;</li>
  <li><b>u/CmoneyPlayz</b> (OP, creator) hinted &ldquo;Microsoft&rdquo; and &ldquo;It&rsquo;s a font.&rdquo;; u/Lozzoe later said they would &ldquo;recognize that anywhere&rdquo;.</li>
  <li>u/CamRo3911&rsquo;s &ldquo;greekenlaiten&rdquo; reading is a joke (they insisted &ldquo;It&rsquo;s not&rdquo;); u/Natetheslayer0330 asked for hints.</li>
  <li>Tool: <a href="__LJ__">LingoJam Wingdings Translator</a> (anonymous user-made LingoJam page; <a href="__LJWB__">Wayback copy of 2018-11-30</a>). Font: Microsoft Wingdings.</li>
</ul>

<h2 id="transcription">3. Transcription (code points)</h2>
<p>The body is 29 code points: 13 symbols, each followed by VARIATION SELECTOR-15 (U+FE0E, &ldquo;show as text, not emoji&rdquo;), and 3 spaces. Raw bytes are in <a href="src/ciphertext.txt">src/ciphertext.txt</a>.</p>
<table>
<tr><th class=r>#</th><th>glyph</th><th>code points</th><th>Unicode name</th><th>Wingdings key</th></tr>
__CP_ROWS__
</table>

<h2 id="viz">4. Visualizer</h2>
<p>Each cell is one post symbol over its Wingdings key; colour = symbol type. Click a cell to outline every occurrence of that symbol.</p>
<div class="card"><div class="viz" id="viz">__VIZ__</div><div class="mono" id="vizinfo">&nbsp;</div></div>

<h2 id="method">5. How it reads as Wingdings</h2>
<ol>
  <li><b>The symbols are not hand-made glyphs but Unicode characters.</b> Their names (CANCER, SCORPIUS, AQUARIUS, PISCES, BLACK CIRCLE, WHITE SQUARE, BLACK LOZENGE,
      BLACK MEDIUM LOZENGE, APL QUAD UP CARET) and the U+FE0E after each one are the fingerprint of the LingoJam Wingdings Translator, whose character map
      (unchanged between its 2018 Wayback copy and the live page) uses exactly these code points with U+FE0E.</li>
  <li><b>Zodiac signs pin the alphabet.</b> In Wingdings the twelve zodiac signs sit on consecutive keys starting at <code>^</code> (Aries), <code>_</code> (Taurus), <code>`</code> (Gemini),
      so Cancer = <code>a</code>, Leo = b, Virgo = c, Libra = d, Scorpio = <code>e</code>, Sagittarius = f, Capricorn = g, Aquarius = <code>h</code>, Pisces = <code>i</code>.
      The shapes that follow are <code>l</code> = black circle, <code>o</code> = white square, <code>s</code> = small lozenge, <code>t</code> = large lozenge, <code>y</code> = framed up-caret
      (chart in <a href="#key">&sect;6</a>). Browsers may draw the two lozenges from different fallback fonts, so on screen the &ldquo;medium&rdquo; one (U+2B27, <code>s</code>)
      can look larger than U+29EB (<code>t</code>); in Wingdings itself <code>t</code> is the large one.</li>
  <li><b>Word shapes confirm it:</b> &#x25CF;&#xFE0E;&#x25A1;&#xFE0E;&#x25CF;&#xFE0E; = l-o-l (pattern ABA), the shared &#x2653;&#xFE0E;&#x2B27;&#xFE0E; = &ldquo;is&rdquo; in both &ldquo;this&rdquo; and &ldquo;is&rdquo;, and
      the plaintext is lowercase because Wingdings capitals are hands, faces and religious symbols, none of which occur.</li>
  <li><b>OP&rsquo;s hints</b> (&ldquo;Microsoft&rdquo;, &ldquo;It&rsquo;s a font.&rdquo;) and the two solver comments all point to the same reading.</li>
</ol>

<h2 id="key">6. Key tables</h2>
<h3>6a. Symbols used in the post (symbol &rarr; letter)</h3>
<table><tr><th>symbol</th><th>code point</th><th>Unicode name</th><th>key</th><th class=r>count</th></tr>
__USED_ROWS__
</table>
<h3>6b. Letter &rarr; symbol</h3>
<table><tr><th>letter</th><th>symbol</th><th>code point</th></tr>
__L2G_ROWS__
</table>
<p>The system is a fixed one-to-one substitution: one symbol per key, no homophones, no key. All letters a&ndash;z are in the full table below.</p>
<h3>6c. Microsoft Wingdings keyboard chart (rendered from the font file)</h3>
<img class="fig" src="img/wingdings_chart.png" alt="Wingdings glyphs for keyboard keys 0x20 to 0x7F, with a, e, h, i, l, o, s, t, y highlighted">
<h3>6d. Full LingoJam translator map, printable ASCII (key &rarr; Unicode look-alike)</h3>
<p>Extracted from the translator&rsquo;s <code>charMap</code> (<a href="results/charmap.json">results/charmap.json</a>, 220 entries). Highlighted rows are the letters used in the post.
Note the translator&rsquo;s own quirk: <code>p</code> is given the placeholder &#x25FB;&#xFE0E; that it also uses for keys with no look-alike, so that symbol cannot be decoded uniquely
(collisions: __COLL__). Letters <code>j</code>, <code>k</code> come out without U+FE0E.</p>
<table><tr><th>key</th><th>code</th><th>output</th><th>code points</th><th>Unicode name</th></tr>
__FULL_ASCII__
</table>
<details><summary>Space and the 0x80&ndash;0xFF keys (Windows-1252 characters) in the same map</summary>
<table><tr><th>key</th><th>code</th><th>output</th><th>code points</th><th>Unicode name</th></tr>
__FULL_OTHER__
</table></details>

<h2 id="verify">7. Verification</h2>
<ul>
  <li><b>Decryption:</b> inverting the 2018 translator map turns the post into <code>lol this is easy</code> with no unmapped or ambiguous symbol.</li>
  <li><b>Exact re-encoding:</b> encoding <code>lol this is easy</code> with the same map gives a string identical to the post body, all 29 code points including every U+FE0E
      (<a href="work/decode.py">work/decode.py</a> &rarr; <a href="results/decode.txt">results/decode.txt</a>). A wrong reading could not reproduce the selector pattern and the
      exact code-point choices (e.g. U+29EB vs U+2B27 for t vs s) by chance.</li>
  <li><b>Same tool in 2018:</b> the 2018-11-30 Wayback copy and the 2026 live page have identical 220-entry maps, so this is the translator OP could have used in October 2018.</li>
  <li><b>Against the real font:</b> each post symbol beside the Wingdings.ttf glyph of its key (macOS copy, &copy; 2006 Microsoft, v5.00):</li>
</ul>
<img class="fig" src="img/glyph_compare.png" alt="Each of the nine post symbols next to the Wingdings glyph for l, o, t, h, i, s, e, a, y">
<details><summary>Side test: blind pixel matching of Unicode renderings against all 94 Wingdings glyphs (weak, shown for completeness)</summary>
<p>Rendering the Unicode characters in ordinary fonts and matching them by shape alone against the 94 Wingdings keyboard glyphs gets the circle, square,
Cancer and Scorpio right in every font, Aquarius and Pisces in two of three. Two cases are tied or lost: the two lozenges (<code>s</code>, <code>t</code>) differ only in size, which
shape matching normalises away (always ranks 1&ndash;2), and Unicode fonts draw U+2353 &#x2353; as a tall box while Wingdings <code>y</code> is a wide one.
The code-point re-encoding above is the real proof; this only shows the look-alikes are genuine look-alikes.</p>
<pre>__GLYPH_MATCH__</pre></details>

<h2 id="tool">8. Encoder / decoder</h2>
<p>Uses the LingoJam map from &sect;6d. Decoding ignores U+FE0E, so text pasted with or without the selectors works; the ambiguous placeholder &#x25FB; decodes as <code>[p?]</code>.</p>
<div class="card">
  <div class="label">Plain text &rarr; Wingdings look-alikes</div>
  <textarea id="enc_in">lol this is easy</textarea>
  <button id="enc_btn">Encode</button><button id="enc_copy">Copy</button>
  <div class="out sym" id="enc_out"></div>
</div>
<div class="card">
  <div class="label">Wingdings look-alikes &rarr; plain text</div>
  <textarea id="dec_in" class="sym"></textarea>
  <button id="dec_btn">Decode</button><button id="dec_post">Load the post</button>
  <div class="out" id="dec_out"></div>
</div>

<h2 id="op">9. OP&rsquo;s other activity; &ldquo;do not use Google&rdquo;</h2>
<ul>
  <li>This is u/CmoneyPlayz&rsquo;s only r/DecodeMe post (Arctic Shift <code>posts/search?author=CmoneyPlayz&amp;subreddit=DecodeMe</code> returns just <code>9qr34k</code>; their
      posts elsewhere, 2017&ndash;2021, are memes, games and radio questions). Their other three r/DecodeMe comments are on other people&rsquo;s puzzles
      (<code>7v4k8f</code> by u/ConnerMiler, Feb 2018: &ldquo;Damn this is some cacida shit (lol not even close)&rdquo;; <code>ao3hgq</code> by u/plsdecodemylanguage, Feb 2019;
      <code>c1tqcy</code> by u/Mindraker, Jun 2019) and say nothing more about this one. No follow-up puzzle or later reveal exists beyond the in-thread confirmations.</li>
  <li>&ldquo;DO NOT USE GOOGLE&rdquo; asks solvers not to look up a Wingdings translator; the post is not a quote or famous text. The plaintext is self-referential
      (&ldquo;lol this is easy&rdquo;), and there is no second layer: the body has no other characters, no images, no edits, and the 13 letters are ordinary English.</li>
</ul>

<h2 id="files">10. Files</h2>
<ul>
  <li><a href="src/pullpush-post-9qr34k.json">src/pullpush-post-9qr34k.json</a>: post record (PullPush)</li>
  <li><a href="src/arctic-shift-comments-9qr34k.json">src/arctic-shift-comments-9qr34k.json</a>: all 15 comments (Arctic Shift)</li>
  <li><a href="src/arctic-shift-op-posts-decodeme.json">src/arctic-shift-op-posts-decodeme.json</a>, <a href="src/arctic-shift-op-comments-decodeme.json">src/arctic-shift-op-comments-decodeme.json</a>,
      <a href="src/pullpush-threads-op-commented-on.json">src/pullpush-threads-op-commented-on.json</a>: OP history checks</li>
  <li><a href="src/ciphertext.txt">src/ciphertext.txt</a>: the post body, UTF-8</li>
  <li><a href="src/lingojam-WingdingsTranslator-wayback-20181130.html.txt">src/lingojam-WingdingsTranslator-wayback-20181130.html.txt</a>, <a href="src/lingojam-WingdingsTranslator-2026-12-15.html.txt">src/lingojam-WingdingsTranslator-2026-12-15.html.txt</a>: translator pages saved as text (map source)</li>
  <li><a href="work/decode.py">work/decode.py</a>: extract map, decode, re-encode check &rarr; <a href="results/decode.txt">results/decode.txt</a>, <a href="results/charmap.json">results/charmap.json</a></li>
  <li><a href="work/make_figures.py">work/make_figures.py</a>: Wingdings chart, comparison figure, thumbnail, blind match &rarr; <a href="results/glyph_match.txt">results/glyph_match.txt</a></li>
  <li><a href="work/build_index.py">work/build_index.py</a>: builds this page</li>
  <li>img/: <a href="img/wingdings_chart.png">wingdings_chart.png</a>, <a href="img/glyph_compare.png">glyph_compare.png</a>, <a href="img/thumb_panel.png">thumb_panel.png</a></li>
</ul>

<h2 id="sources">11. Sources</h2>
<ul>
  <li>Reddit post: <a href="__POST_URL__">__POST_URL__</a> (u/CmoneyPlayz)</li>
  <li>Archive APIs: <a href="__PP_POST__">__PP_POST__</a>; <a href="__AS_COM__">__AS_COM__</a>; Arctic Shift author searches
      <code>posts/search?author=CmoneyPlayz</code>, <code>comments/search?author=CmoneyPlayz&amp;subreddit=DecodeMe</code></li>
  <li>Commenters credited: u/DeadSpeaker (first solution), u/3D-Printed (explicit translation), u/CmoneyPlayz (OP, hints, confirmations), u/Lozzoe, u/CamRo3911, u/Natetheslayer0330</li>
  <li>LingoJam Wingdings Translator: <a href="__LJ__">__LJ__</a>; Wayback 2018: <a href="__LJWB__">__LJWB__</a></li>
  <li>Wingdings font: macOS <code>/System/Library/Fonts/Supplemental/Wingdings.ttf</code> (Microsoft, version 5.00)</li>
</ul>
</main>
<script>
(function () {
  "use strict";
  var MAP = __CHARMAP__;
  var POST = __POST_JS__;
  var VS = "︎";
  var inv = Object.create(null);
  Object.keys(MAP).forEach(function (k) {
    var v = MAP[k].split(VS).join("");
    if (!inv[v]) inv[v] = [];
    inv[v].push(k);
  });
  var vals = Object.keys(inv).sort(function (a, b) { return b.length - a.length; });
  function encode(s) {
    var out = "";
    for (var ch of s) out += (MAP[ch] !== undefined ? MAP[ch] : ch);
    return out;
  }
  function decode(s) {
    s = s.split(VS).join("");
    var out = "", i = 0;
    outer: while (i < s.length) {
      for (var j = 0; j < vals.length; j++) {
        var v = vals[j];
        if (s.substr(i, v.length) === v) {
          var ks = inv[v];
          out += ks.length === 1 ? ks[0] : (ks.indexOf("p") >= 0 ? "[p?]" : "[" + ks.join("|") + "]");
          i += v.length;
          continue outer;
        }
      }
      out += s[i];
      i += 1;
    }
    return out;
  }
  var $ = function (id) { return document.getElementById(id); };
  $("enc_btn").onclick = function () { $("enc_out").textContent = encode($("enc_in").value); };
  $("enc_copy").onclick = function () { if (navigator.clipboard) navigator.clipboard.writeText($("enc_out").textContent); };
  $("dec_btn").onclick = function () { $("dec_out").textContent = decode($("dec_in").value); };
  $("dec_post").onclick = function () { $("dec_in").value = POST; $("dec_out").textContent = decode(POST); };
  $("enc_out").textContent = encode($("enc_in").value);
  $("dec_in").value = POST;
  $("dec_out").textContent = decode(POST);
  var cells = document.querySelectorAll("#viz .cell");
  Array.prototype.forEach.call(cells, function (c) {
    c.addEventListener("click", function () {
      var g = c.getAttribute("data-g"), n = 0;
      Array.prototype.forEach.call(cells, function (d) {
        var on = d.getAttribute("data-g") === g;
        d.classList.toggle("on", on);
        if (on) n += 1;
      });
      $("vizinfo").textContent = c.getAttribute("title") + "  (" + n + "x in the post)";
    });
  });
})();
</script>
</body>
</html>
"""

ct_display = E(CT).replace(VS, "&#xFE0E;")
subs = {
    "__POST_URL__": POST_URL, "__AS_POST__": AS_POST, "__AS_COM__": AS_COM, "__PP_POST__": PP_POST,
    "__LJ__": LJ, "__LJWB__": LJWB,
    "__CT_DISPLAY__": ct_display, "__CT_CP__": cp(CT),
    "__POST_TIME__": utc(post["created_utc"]),
    "__COMMENT_ROWS__": "\n".join(comment_rows), "__CP_ROWS__": "\n".join(cp_rows),
    "__VIZ__": viz_html, "__USED_ROWS__": "\n".join(used_rows), "__L2G_ROWS__": "\n".join(l2g_rows),
    "__COLL__": coll_html, "__FULL_ASCII__": full_rows(ascii_keys), "__FULL_OTHER__": full_rows(other_keys),
    "__GLYPH_MATCH__": E(glyph_match), "__CHARMAP__": charmap_js, "__POST_JS__": json.dumps(CT, ensure_ascii=True),
}
for k, v in subs.items():
    page = page.replace(k, v)
assert "{{" not in page and "{%" not in page, "Liquid-unsafe sequence"
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(page)
print("wrote index.html", len(page), "bytes")
