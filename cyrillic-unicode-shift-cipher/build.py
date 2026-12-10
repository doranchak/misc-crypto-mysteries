#!/usr/bin/env python3
"""Build index.html: report + visualizers + encoder/decoder for
u/Away-Choice-8630's two "friend" ciphers (r/Cipher, 28 Jul 2026).

Run:  python3 build.py
"""
import html, string, unicodedata, os

HERE = os.path.dirname(os.path.abspath(__file__))
C1 = "лёњЈмёѕЈЪэњіэњћЕдээ"
K1 = 1000
P1 = "".join(chr(ord(c) - K1) for c in C1)
assert P1 == "Sir Tim Berners-Lee"
assert "".join(chr(ord(c) + K1) for c in P1) == C1

C2 = "25/8/11/17/26/ /26/23/10/25/1/14"
S2 = 4
U = string.ascii_uppercase
NUMS = [None if t.strip() == "" else int(t) for t in C2.split("/")]
P2 = "".join(" " if n is None else U[(n - 1 + S2) % 26] for n in NUMS)
assert P2 == "CLOUD DANCER"
assert "/".join(" " if ch == " " else str((U.index(ch) - S2) % 26 + 1) for ch in P2) == C2

POST = "https://www.reddit.com/r/Cipher/comments/1v94rba/%D0%BB%D1%91%D1%9A%D1%98%D0%BC%D1%91%D1%95%D1%98%D1%8A%D1%8D%D1%9A%D1%96%D1%8D%D1%9A%D1%9B%D0%B5%D0%B4%D1%8D%D1%8D_can_anyone_help_me_with_it/"
POST2 = "https://www.reddit.com/r/Cipher/comments/1v99z6p/258111726_26231025114_new_one_for/"
POST3 = "https://www.reddit.com/r/Cipher/comments/1va4kz2/help_me_solve_this_cipher/"
POST_X = "https://www.reddit.com/r/ciphers/comments/1v94qgv/"
E = html.escape


def uname(c):
    try:
        return unicodedata.name(c).title().replace("Cyrillic ", "")
    except ValueError:
        return "?"


# ---- cipher 1: per-character table --------------------------------------
rows1 = []
for i, c in enumerate(C1):
    cp = ord(c)
    p = chr(cp - K1)
    shown = "&#9251;" if p == " " else E(p)
    rows1.append(
        f"<tr><td class=mono>{i+1}</td><td class=glyph>{E(c)}</td>"
        f"<td class=mono>U+{cp:04X}</td><td class=small>{E(uname(c))}</td>"
        f"<td class=mono>{cp}</td><td class=mono>{cp - K1}</td>"
        f"<td class='glyph pt'>{shown}</td></tr>")
rows1 = "\n".join(rows1)

# ---- cipher 1: strip visualizer --------------------------------------------
strip1 = "".join(
    f"<div class=cell><div class=ct>{E(c)}</div><div class=num>{ord(c)}</div>"
    f"<div class=arr>&minus;1000</div><div class=num>{ord(c)-K1}</div>"
    f"<div class=pt>{'&#9251;' if c2 == ' ' else E(c2)}</div></div>"
    for c, c2 in zip(C1, P1))

# ---- cipher 1: Unicode block map U+0400..U+046F ------------------------------
used = {}
for c in C1:
    used[ord(c)] = used.get(ord(c), 0) + 1
grid = ["<div class=ugrid><div class=uh></div>" +
        "".join(f"<div class=uh>{x:X}</div>" for x in range(16))]
for row in range(0x400, 0x470, 16):
    grid.append(f"<div class=uh>U+{row:04X}</div>")
    for cp in range(row, row + 16):
        a = cp - K1
        ch = chr(cp)
        if 32 <= a <= 126:
            asc = "&#9251;" if a == 32 else E(chr(a))
            cls = "uc used" if cp in used else "uc"
            if chr(a).isupper():
                cls += " up"
            elif chr(a).islower():
                cls += " lo"
            title = f"U+{cp:04X} {uname(ch)} → ASCII {a} {chr(a)!r}"
            badge = f"<span class=cnt>{used[cp]}</span>" if cp in used else ""
            grid.append(f"<div class='{cls}' title='{E(title)}'>{badge}<b>{E(ch)}</b><i>{asc}</i></div>")
        else:
            grid.append(f"<div class='uc off' title='U+{cp:04X} → {a} (not printable)'><b>{E(ch)}</b><i>&middot;</i></div>")
grid.append("</div>")
grid = "\n".join(grid)

# ---- cipher 1: offset brute force ------------------------------------------
lo, hi = min(map(ord, C1)), max(map(ord, C1))
brute1 = []
for k in range(hi - 126, lo - 32 + 1):
    t = "".join(chr(ord(c) - k) for c in C1)
    cls = " class=hit" if k == K1 else ""
    brute1.append(f"<tr{cls}><td class=mono>&minus;{k}</td><td class=mono>{E(t)}</td></tr>")
brute1 = "\n".join(brute1)

# ---- cipher 2: strip ----------------------------------------------------------
strip2 = []
for n, p in zip(NUMS, P2):
    if n is None:
        strip2.append("<div class='cell gap'><div class=num>&nbsp;</div><div class=ct>&nbsp;</div>"
                      "<div class=arr>&nbsp;</div><div class=pt>&nbsp;</div></div>")
    else:
        strip2.append(f"<div class=cell><div class=num>{n}</div><div class=ct>{U[n-1]}</div>"
                      f"<div class=arr>+4</div><div class=pt>{p}</div></div>")
strip2 = "".join(strip2)

brute2 = []
for s in range(26):
    t = "".join(" " if n is None else U[(n - 1 + s) % 26] for n in NUMS)
    cls = " class=hit" if s == S2 else ""
    brute2.append(f"<tr{cls}><td class=mono>+{s}</td><td class=mono>{t}</td></tr>")
brute2 = "\n".join(brute2)

alpha_row = "".join(f"<td>{U[i]}</td>" for i in range(26))
num_row = "".join(f"<td>{(i - S2) % 26 + 1}</td>" for i in range(26))

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>лёњЈмёѕЈЪэњіэњћЕдээ — solved: Unicode shift (and an A1Z26 follow-up)</title>
<style>
  :root {{
    --bg:#fafaf8; --fg:#1d1d1b; --muted:#6b6b66; --line:#dcdcd4; --card:#fff;
    --accent:#0b6e4f; --accent-bg:#e3f3ec; --warn:#a4400f; --warn-bg:#fbeadf;
    --up:#d6e4ff; --lo:#ffe3c4; --off:#efefea;
    --mono: ui-monospace,"SF Mono",Menlo,Consolas,monospace;
  }}
  @media (prefers-color-scheme: dark) {{
    :root {{ --bg:#17181a; --fg:#e8e8e3; --muted:#9a9a92; --line:#333537; --card:#1f2022;
      --accent:#5fd1a2; --accent-bg:#173326; --warn:#f0a070; --warn-bg:#3a2416;
      --up:#24385e; --lo:#5a3b17; --off:#232426; }}
  }}
  *{{box-sizing:border-box}}
  body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}}
  main{{max-width:1000px;margin:0 auto;padding:32px 20px 80px}}
  h1{{font-size:1.6rem;margin:0 0 4px}}
  h2{{font-size:1.15rem;margin:40px 0 8px;padding-top:8px;border-top:1px solid var(--line)}}
  h3{{font-size:1rem;margin:20px 0 6px}}
  p{{margin:8px 0}} .sub{{color:var(--muted);margin-bottom:18px}}
  code,.mono{{font-family:var(--mono);font-size:.9em}}
  .card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 18px;margin:12px 0}}
  .answers{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px}}
  .answer{{background:var(--accent-bg);border-color:var(--accent);margin:0}}
  .answer .ctline{{font-size:1.15rem}}
  .answer .big{{font-size:1.45rem;font-weight:650;margin:6px 0 2px;color:var(--accent)}}
  .label{{font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}}
  .ctline{{font-family:var(--mono);word-break:break-all}}
  .note{{background:var(--warn-bg);border:1px solid var(--warn);border-radius:8px;padding:10px 14px;font-size:.93rem;margin:12px 0}}
  table{{border-collapse:collapse;width:100%;font-size:.88rem}}
  th,td{{border-bottom:1px solid var(--line);padding:4px 8px;text-align:left;vertical-align:middle}}
  th{{color:var(--muted);font-weight:600}}
  tr.hit td{{background:var(--accent-bg);font-weight:650}}
  td.glyph{{font-size:1.25rem;font-family:var(--mono)}} td.small{{font-size:.8rem;color:var(--muted)}}
  .pt{{color:var(--accent)}}
  .strip{{display:flex;flex-wrap:wrap;gap:4px;margin:10px 0}}
  .strip .cell{{border:1px solid var(--line);background:var(--card);border-radius:6px;padding:4px 1px;width:46px;text-align:center}}
  .strip .cell.gap{{background:transparent;border-style:dashed;width:22px}}
  .strip .ct{{font-family:var(--mono);font-size:1.3rem}}
  .strip .num{{font-family:var(--mono);font-size:.75rem;color:var(--muted)}}
  .strip .arr{{font-family:var(--mono);font-size:.65rem;color:var(--warn)}}
  .strip .pt{{font-family:var(--mono);font-size:1.3rem;font-weight:700}}
  .ugrid{{display:grid;grid-template-columns:64px repeat(16,minmax(0,1fr));gap:2px;font-family:var(--mono);margin:10px 0}}
  .uh{{font-size:.68rem;color:var(--muted);text-align:center;align-self:center}}
  .uc{{position:relative;border:1px solid var(--line);border-radius:4px;text-align:center;padding:2px 0;background:var(--card);line-height:1.15}}
  .uc b{{display:block;font-size:1rem;font-weight:500}} .uc i{{display:block;font-style:normal;font-size:.72rem;color:var(--muted)}}
  .uc.up{{background:var(--up)}} .uc.lo{{background:var(--lo)}} .uc.off{{background:var(--off);opacity:.55}}
  .uc.used{{outline:2px solid var(--accent);outline-offset:-1px}} .uc.used i{{color:var(--fg);font-weight:700}}
  .uc .cnt{{position:absolute;top:-6px;right:-4px;background:var(--accent);color:var(--bg);border-radius:8px;font-size:.6rem;padding:0 4px}}
  .legend span{{display:inline-block;padding:1px 8px;border-radius:4px;margin-right:6px;font-size:.8rem;border:1px solid var(--line)}}
  .keytab{{table-layout:fixed}} .keytab td{{text-align:center;font-family:var(--mono);padding:3px 2px}} .keytab th{{text-align:right;padding-right:6px;width:70px}}
  table.brute td:first-child,table.brute th:first-child{{width:90px}}
  .thread .c{{border-left:3px solid var(--line);padding:2px 0 2px 12px;margin:8px 0}}
  .thread .c.op{{border-left-color:var(--accent)}} .thread .c.r{{margin-left:24px}}
  .thread .who{{font-size:.8rem;color:var(--muted)}}
  label.field{{display:block;margin:10px 0 2px;font-size:.85rem;color:var(--muted)}}
  input[type=text],input[type=number],textarea{{width:100%;font-family:var(--mono);font-size:.95rem;padding:8px 10px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--fg)}}
  .row{{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0;align-items:center}}
  .row input{{width:110px}}
  button{{font:inherit;font-size:.85rem;padding:6px 12px;border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:6px;cursor:pointer}}
  button:hover{{border-color:var(--accent)}}
  .out{{font-family:var(--mono);padding:10px 12px;background:var(--bg);border:1px dashed var(--line);border-radius:6px;word-break:break-all;white-space:pre-wrap;min-height:2.6em;font-size:1.05rem}}
  ul{{margin:6px 0 6px 20px;padding:0}} li{{margin:3px 0}}
  a{{color:var(--accent)}}
</style>
</head>
<body>
<main>
<h1>лёњЈмёѕЈЪэњіэњћЕдээ &mdash; solved</h1>
<p class="sub">It looks like Cyrillic, but it is plain English moved up the Unicode table: every character is its ASCII original plus 1000. A follow-up from the same friend, <code>25/8/11/17/26/ /26/23/10/25/1/14</code>, is A1Z26 numbers with a Caesar shift of 4.</p>
<p class="sub" style="margin-top:-8px">Source: <a href="{POST}">r/Cipher &ldquo;лёњЈмёѕЈЪэњіэњћЕдээ Can anyone help me with it?&rdquo;</a>, posted by u/Away-Choice-8630 on 28&nbsp;July&nbsp;2026, who said a friend made it. The same text was cross-posted <a href="{POST_X}">to r/ciphers</a>, and the number string got <a href="{POST2}">its own thread</a> too.</p>

<div class="answers">
  <div class="card answer">
    <div class="label">Cipher 1 &middot; {len(C1)} characters</div>
    <div class="ctline">{C1}</div>
    <div class="big">{E(P1)}</div>
    <div>Unicode code point &minus;&nbsp;1000, character by character.</div>
  </div>
  <div class="card answer">
    <div class="label">Cipher 2 &middot; 11 numbers</div>
    <div class="ctline">{C2}</div>
    <div class="big">{P2}</div>
    <div>Read the numbers as A1Z26 (1&nbsp;=&nbsp;A), then shift each letter forward 4.</div>
  </div>
</div>

<div class="note"><b>Why OP said &ldquo;not the correct one&rdquo;.</b> Both decodes are certain. Each round-trips exactly, and they are the only readable outputs in their whole key space (tables below). OP still turned both down, because this is a <b>puzzle hunt</b>. OP's third post from the friend contains the Atbash line <code>Sld ziv blf orprmt gsrh sfmg hl uzi</code> = &ldquo;How are you liking this hunt so far&rdquo;. In a hunt, the decoded text is a clue, and the answer the friend wants comes one step later. See <a href="#hunt">the hunt layer</a>.</div>

<h2>Cipher 1: how it works</h2>
<p>Each character of the message is replaced by the character exactly 1000 code points higher. The printable ASCII range (32&ndash;126) moves to U+0408&ndash;U+0466, which sits inside the Unicode <b>Cyrillic</b> block. That is why the result looks Russian or Serbian, and why it uses rarer Serbian/Macedonian letters such as Ј, њ, ћ, ѕ and і. Uppercase A&ndash;Z lands on Щ&hellip;т, lowercase a&ndash;z on щ&hellip;Ѣ, the space on Ј and the hyphen on Е.</p>
<div class="strip">{strip1}</div>

<h3>Character table</h3>
<table>
<tr><th>#</th><th>Cipher</th><th>Code point</th><th>Unicode name</th><th>Decimal</th><th>&minus;1000</th><th>Plain</th></tr>
{rows1}
</table>

<h3>Where the alphabet lands: Unicode U+0400&ndash;U+046F</h3>
<p>Every cell shows the Cyrillic character and, below it, the ASCII character it stands for under the &minus;1000 rule. Cells used in the ciphertext are outlined, with a count badge. Hover a cell for its name.</p>
<p class="legend"><span style="background:var(--up)">uppercase A&ndash;Z</span><span style="background:var(--lo)">lowercase a&ndash;z</span><span>digits / punctuation</span><span style="background:var(--off);opacity:.6">outside printable ASCII</span></p>
{grid}

<h3>Why 1000 and no other offset</h3>
<p>The ciphertext's code points run from U+{lo:04X} ({lo}) to U+{hi:04X} ({hi}). Only offsets {hi-126}&ndash;{lo-32} put <em>every</em> character back into printable ASCII. Of those twelve, only &minus;1000 reads as language (solve.py scores the words against the system dictionary):</p>
<table class=brute>
<tr><th>Offset</th><th>Result</th></tr>
{brute1}
</table>
<p>The decode also preserves the original capitals and the hyphen in &ldquo;Berners-Lee&rdquo;, as you would expect from a converter that shifts whole code points. Online &ldquo;Unicode shift&rdquo; tools with a numeric offset do exactly this. u/FermiEtSchrodinger posted this decode in the thread 2 hours after the post.</p>

<h2>Cipher 2: how it works</h2>
<p>The slashes separate numbers 1&ndash;26, and the lone space between two slashes marks the gap between words. Read straight as A1Z26 the numbers give <code>YHKQZ ZWJYAN</code>, which is a Caesar-shifted text. Moving every letter forward 4 gives <b>CLOUD DANCER</b>. When enciphering, the friend did the reverse: each letter moved back 4 (C&rarr;Y), then was written as its alphabet position.</p>
<div class="strip">{strip2}</div>

<h3>Key table (plain letter &rarr; number written)</h3>
<table class="keytab">
<tr><th>Plain</th>{alpha_row}</tr>
<tr><th>Number</th>{num_row}</tr>
</table>

<h3>All 26 shifts</h3>
<table class=brute>
<tr><th>Shift</th><th>A1Z26 + shift</th></tr>
{brute2}
</table>
<p>u/Ifyouliveinadream posted &ldquo;cloud dancer&rdquo; under a spoiler tag on the number-string thread. As with the first cipher, OP replied &ldquo;Nope&rdquo;.</p>

<h2 id="hunt">The hunt layer: from decode to answer</h2>
<p>Each decode names something, and the hunt then asks for a fact <em>about</em> it:</p>
<ul>
  <li><b>Sir Tim Berners-Lee</b> invented the World Wide Web (proposed at CERN, 1989). He is often wrongly credited with the Internet itself. The Internet grew out of the US Defense Department's <b>ARPA</b>, whose ARPANET was designed in the late 1960s, with the first link made in October 1969. ARPA was renamed DARPA in 1972. OP's stated answer, <b>&ldquo;DARPA1960s&rdquo;</b>, is exactly that step: the network under the web, and when it began. The friend's question was never posted, so this link is inferred, but it is the only one that connects the two.</li>
  <li><b>Cloud Dancer</b> is Pantone's Color of the Year for 2026, <b>PANTONE 11-4201 Cloud Dancer</b>, a &ldquo;lofty white&rdquo; announced on 4 December 2025 and the first white ever chosen. Following the pattern of the first answer (who + when), the hunt answer is likely something like <code>Pantone2026</code> or <code>PANTONE11-4201</code>. <em>This is a guess</em>: OP never said what the answer to the second clue was, and the friend's wording of the question is unknown.</li>
</ul>

<h2>The thread</h2>
<div class="thread">
  <div class="c op"><div class="who">u/Away-Choice-8630 (OP) &middot; post, 28 Jul 2026 17:14 UTC</div>лёњЈмёѕЈЪэњіэњћЕдээ Can anyone help me with it? <span class="small" style="color:var(--muted)">(r/ciphers copy: &ldquo;This is a cipher made by one of my friends can anyone help me with it?&rdquo;)</span></div>
  <div class="c"><div class="who">u/FermiEtSchrodinger &middot; 19:03 UTC</div>Answer is: Sir Tim Berners-Lee. It&rsquo;s a Unicode code-point shift. Subtract 1,000 from each character.</div>
  <div class="c op r"><div class="who">u/Away-Choice-8630 (OP) &middot; 19:05 UTC</div>Sorry not the correct one</div>
  <div class="c op"><div class="who">u/Away-Choice-8630 (OP) &middot; 20:16 UTC</div>The solution was DARPA1960s</div>
  <div class="c op"><div class="who">u/Away-Choice-8630 (OP) &middot; 20:16 UTC</div>I got another one for 25/8/11/17/26/ /26/23/10/25/1/14</div>
  <div class="c op"><div class="who">u/Away-Choice-8630 (OP) &middot; <a href="{POST2}">new post</a>, 20:17 UTC</div>25/8/11/17/26/ /26/23/10/25/1/14 New one for</div>
  <div class="c r"><div class="who">u/Ifyouliveinadream &middot; 21:01 UTC</div>cloud dancer ? <span style="color:var(--muted)">(spoiler-tagged)</span></div>
  <div class="c op r" style="margin-left:48px"><div class="who">u/Away-Choice-8630 (OP) &middot; 29 Jul 08:17 UTC</div>Nope</div>
</div>
<p>A day later OP posted a longer, multi-part message from the same friend (<a href="{POST3}">&ldquo;HELP ME SOLVE THIS CIPHER&rdquo;</a>: Polybius-like digit pairs, up/down arrows, a slash-separated number string with URL-style <code>? = &amp;</code>, an Atbash sentence and a 336-digit hex blob). Only the Atbash sentence there is decoded (by u/ComfortableEnergy684: &ldquo;How are you liking this hunt so far&rdquo;). The rest of that post is outside this report.</p>

<h2>Try it</h2>
<div class="card">
  <h3 style="margin-top:0">Unicode code-point shift</h3>
  <label class="field" for="u_in">Text</label>
  <textarea id="u_in" rows="2">{C1}</textarea>
  <div class="row">
    <label class="field" for="u_k" style="margin:0">Offset</label>
    <input id="u_k" type="number" value="1000">
    <button id="u_dec">Decode (subtract)</button>
    <button id="u_enc">Encode (add)</button>
    <button id="u_scan">Scan all printable offsets</button>
  </div>
  <div class="label">Result</div>
  <div class="out" id="u_out"></div>
</div>
<div class="card">
  <h3 style="margin-top:0">A1Z26 + Caesar</h3>
  <label class="field" for="a_in">Numbers (slash-separated, <code>/ /</code> for a space) or text</label>
  <textarea id="a_in" rows="2">{C2}</textarea>
  <div class="row">
    <label class="field" for="a_k" style="margin:0">Shift</label>
    <input id="a_k" type="number" value="4">
    <button id="a_dec">Decode numbers</button>
    <button id="a_enc">Encode text</button>
    <button id="a_all">All 26 shifts</button>
  </div>
  <div class="label">Result</div>
  <div class="out" id="a_out"></div>
</div>

<h2>Files</h2>
<ul>
  <li><a href="solve.py">solve.py</a> scans every printable code-point offset and all 26 Caesar shifts, scores them against the system dictionary, and checks that re-encoding gives back both ciphertexts exactly.</li>
  <li><a href="build.py">build.py</a> generates this page.</li>
</ul>
</main>
<script>
const $ = id => document.getElementById(id);
function ushift(s, k) {{
  let out = "";
  for (const ch of s) {{
    const cp = ch.codePointAt(0) + k;
    out += (cp >= 0 && cp <= 0x10FFFF) ? String.fromCodePoint(cp) : "\\uFFFD";
  }}
  return out;
}}
$("u_dec").onclick = () => $("u_out").textContent = ushift($("u_in").value, -parseInt($("u_k").value || 0));
$("u_enc").onclick = () => $("u_out").textContent = ushift($("u_in").value, parseInt($("u_k").value || 0));
$("u_scan").onclick = () => {{
  const cps = [...$("u_in").value].map(c => c.codePointAt(0));
  if (!cps.length) return;
  const lo = Math.min(...cps), hi = Math.max(...cps), lines = [];
  for (let k = hi - 126; k <= lo - 32; k++) lines.push("-" + k + "  " + ushift($("u_in").value, -k));
  $("u_out").textContent = lines.length ? lines.join("\\n") : "No single offset maps every character into printable ASCII.";
}};
const A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
const mod = (a, n) => ((a % n) + n) % n;
function adec(s, k) {{
  return s.split("/").map(t => {{
    if (t.trim() === "") return t.length ? " " : "";
    const n = parseInt(t, 10);
    return (n >= 1 && n <= 26) ? A[mod(n - 1 + k, 26)] : "?";
  }}).join("");
}}
function aenc(s, k) {{
  const out = [];
  for (const ch of s.toUpperCase()) {{
    if (ch === " ") out.push(" ");
    else if (A.includes(ch)) out.push(String(mod(A.indexOf(ch) - k, 26) + 1));
  }}
  return out.join("/");
}}
$("a_dec").onclick = () => $("a_out").textContent = adec($("a_in").value, parseInt($("a_k").value || 0));
$("a_enc").onclick = () => $("a_out").textContent = aenc($("a_in").value, parseInt($("a_k").value || 0));
$("a_all").onclick = () => {{
  const lines = [];
  for (let k = 0; k < 26; k++) lines.push("+" + String(k).padStart(2) + "  " + adec($("a_in").value, k));
  $("a_out").textContent = lines.join("\\n");
}};
$("u_dec").click(); $("a_dec").click();
</script>
</body>
</html>
"""
open(os.path.join(HERE, "index.html"), "w").write(page)
print("wrote index.html", len(page), "bytes")
