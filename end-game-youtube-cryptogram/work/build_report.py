"""Generate index.html for the End Game cryptogram report.
Run from the report folder:  /opt/homebrew/bin/python3.11 -I work/build_report.py
Inputs: work/ct.txt, results/analysis.txt, results/clue_beaufort.txt, src/comments_de.json"""
import html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
def rd(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
esc = html.escape

LINES = rd('work/ct.txt').split()
CT = ''.join(LINES)
ANALYSIS = rd('results/analysis.txt')
CLUE_CT = ["Zalptanry fgmt afy bmqz zqt xjpj ihpm zgn.",
           "Qxnz exfghadv wj tznjgqqdz.",
           "Mziwadv vqa yfnw ebq qace ybchiq."]
KEY = 'BOXENTRIQ'
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

# ---------- counts table ----------
rows = []
tl = td = 0
for i, l in enumerate(LINES, 1):
    a = sum(c.isalpha() for c in l); d = sum(c.isdigit() for c in l); tl += a; td += d
    rows.append('<tr><td>%d</td><td class="mono">%s</td><td>%d</td><td>%d</td><td>%d</td></tr>' % (i, esc(l), len(l), a, d))
rows.append('<tr class="tot"><td colspan="2">total</td><td>%d</td><td>%d</td><td>%d</td></tr>' % (tl + td, tl, td))
COUNTS = '\n'.join(rows)

# ---------- Beaufort key tables ----------
# Beaufort is reciprocal: plain = K - cipher, cipher = K - plain (mod 26); one table serves both directions.
bt = ['<tr><th>key letter</th>' + ''.join('<th>%s</th>' % c for c in A) + '</tr>']
for k in KEY:
    kv = A.index(k)
    bt.append('<tr><th>%s</th>' % k + ''.join('<td>%s</td>' % A[(kv - j) % 26] for j in range(26)) + '</tr>')
BEAU = '\n'.join(bt)

# per-position alignment of the clue (key runs continuously over letters only)
align = []
ki = 0
for line in CLUE_CT:
    c_row, k_row, p_row = [], [], []
    for ch in line:
        if ch.isalpha():
            k = KEY[ki % len(KEY)]; ki += 1
            p = A[(A.index(k) - A.index(ch.upper())) % 26]
            c_row.append(ch.upper()); k_row.append(k); p_row.append(p)
        else:
            c_row.append(ch if ch != ' ' else ' '); k_row.append(' '); p_row.append(ch if ch != ' ' else ' ')
    def cells(r, cls): return ''.join('<span class="%s">%s</span>' % (cls, esc(x)) for x in r)
    align.append('<div class="al"><div>%s</div><div>%s</div><div>%s</div></div>' % (cells(c_row, 'c'), cells(k_row, 'k'), cells(p_row, 'p')))
ALIGN = '\n'.join(align)
CLUE_PT = []
ki = 0
for line in CLUE_CT:
    o = []
    for ch in line:
        if ch.isalpha():
            k = KEY[ki % len(KEY)]; ki += 1
            p = A[(A.index(k) - A.index(ch.upper())) % 26]
            o.append(p if ch.isupper() else p.lower())
        else: o.append(ch)
    CLUE_PT.append(''.join(o))

# ---------- comments ----------
com = json.load(open(os.path.join(ROOT, 'src/comments_de.json'), encoding='utf-8'))
NOTES = {
 1749586: 'Suggests &ldquo;chestega&rdquo; (chess-notation steganography, Desoky &amp; Younis). <em>Check:</em> the block uses 0, 9 and letters beyond h, so it is not plain algebraic chess notation.',
 1749591: 'Points to James Frey&rsquo;s <em>Endgame</em> book series. No connection was ever shown.',
 1749602: 'Suggests a 6&times;6 Playfair (ET is the only bigram that occurs three times; he suggests it stands for TH). <em>Refuted below:</em> the text has same-symbol digraphs (QQ, GG, VV, 33, YY) in both possible digraph alignments, which Playfair can never produce.',
 1749616: 'Kasiski: N45E repeats at distance 35 and XET at distance 28, so period 7 / key ENDGAME, with a 36-symbol Vigen&egrave;re. <em>Tested below:</em> the distances are real, but no period-7 polyalphabetic reading exists (column IC far below English; a planted ENDGAME control is recovered 100%, the real text gives noise).',
 1749619: 'A cryptic verse in which every &ldquo;y&rdquo; is missing (an[y], man[y], ever[y]thing &times;2), signed &ldquo;^^vvY&rdquo;. It apparently plays on the red Y. Michael never explained it, and nothing shows that it comes from the video.',
 1749620: 'Notes his 2014 post about the <em>Endgame</em> (James Frey) prize puzzle and says he sees no connection.',
 1749635: 'Transcribes the &ldquo;P.S.&rdquo; clue shown at about 2:46 and decrypts it as Beaufort with key <b>boxentriq</b>. <b>Verified below.</b>',
 1749693: 'Links Part 1 of the creator&rsquo;s own solution video (now deleted).',
 1749836: 'Links Part 2 of the solution and reports the creator&rsquo;s explanation: <b>the cipher was simply random letters and numbers; only how many letters and numbers were in the image mattered; the puzzle has a religious theme.</b>',
}
crow = []
for c in com:
    t = re.sub(r'<[^>]+>', '', c['content']['rendered']); t = html.unescape(t).strip()
    crow.append('<tr><td>%s</td><td><b>%s</b></td><td class="q">%s</td><td>%s</td></tr>' % (
        c['date'][:16].replace('T', ' '), esc(c['author_name']),
        esc(t).replace('\n', '<br>'), NOTES.get(c['id'], '')))
COMMENTS = '\n'.join(crow)

# ---------- page ----------
PAGE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The &ldquo;End Game&rdquo; P.S. cryptogram (Klausis Krypto Kolumne, Dec 2021)</title>
<style>
body { font-family: -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; max-width: 1100px; margin: 0 auto; padding: 1em 1.4em 4em; color: #1d1d1d; line-height: 1.5; }
h1 { font-size: 1.6em; margin-bottom: .2em; }
h2 { border-bottom: 2px solid #2d6a2d; padding-bottom: .15em; margin-top: 2em; }
h3 { margin-top: 1.4em; }
.verdict { background: #eef6ee; border-left: 6px solid #2d6a2d; padding: .8em 1.1em; }
.toc { background: #f6f6f6; padding: .6em 1.2em; columns: 2; }
.toc li { margin: .1em 0; }
.mono, pre, code, .grid, .al { font-family: Menlo, Consolas, monospace; }
table { border-collapse: collapse; margin: .6em 0; }
td, th { border: 1px solid #ccc; padding: .25em .5em; vertical-align: top; }
th { background: #f0f0f0; }
tr.tot td { font-weight: bold; background: #fafae8; }
.q { font-size: .92em; max-width: 360px; }
img.src { max-width: 100%; border: 1px solid #444; }
pre { background: #f7f7f7; padding: .7em; overflow-x: auto; font-size: .82em; }
.grid { display: inline-block; background: #050805; padding: 10px 12px; border-radius: 4px; }
.grid .row { white-space: nowrap; }
.cell { display: inline-block; width: 1.35em; text-align: center; font-size: 1.15em; margin: 1px 0; border-radius: 2px; color: #3fbf3f; }
.cell.dig { color: #f0b040; }
.cell.red { color: #ff3030 !important; font-weight: bold; }
.cell.hl1 { background: #2a4f8f; color: #fff; }
.cell.hl2 { background: #7a2f7a; color: #fff; }
.cell.mono1 { color: #3fbf3f; }
.ctl label { margin-right: 1em; }
.al { margin: .5em 0 1em; font-size: 1.05em; }
.al span { display: inline-block; width: 1.05em; text-align: center; }
.al .c { color: #555; } .al .k { color: #b06000; font-size: .85em; } .al .p { color: #1a6a1a; font-weight: bold; }
table.key td, table.key th { padding: .12em .32em; font-family: Menlo, Consolas, monospace; font-size: .85em; text-align: center; }
textarea, input[type=text] { font-family: Menlo, Consolas, monospace; font-size: .95em; }
textarea { width: 100%; box-sizing: border-box; }
.tool { background: #fafafa; border: 1px solid #ddd; padding: .8em 1em; }
.small { font-size: .88em; color: #555; }
.warn { background: #fff7e6; border-left: 5px solid #e0a020; padding: .5em 1em; }
</style></head><body>

<h1>The &ldquo;End Game&rdquo; P.S. cryptogram</h1>
<p class="small">Klaus Schmeh, <a href="https://scienceblogs.de/klausis-krypto-kolumne/2021/12/27/das-end-game-kryptogramm/">&ldquo;Das End-Game-Kryptogramm&rdquo;</a>, Klausis Krypto Kolumne, 27 Dec 2021 (<a href="https://scienceblogs.de/klausis-krypto-kolumne/the-end-game-cryptogram/">English version</a>). Report compiled 2026-12-14.</p>

<div class="verdict">
<p><b>Verdict: not a cipher, explained by its creator.</b> The 154-character block of letters and digits headed &ldquo;P.S.&rdquo; appeared in a one-video YouTube channel called <b>End Game</b> in December 2021. Neale Murden brought it to Klaus Schmeh. On 31 Dec 2021 the anonymous creator published a two-part solution video. Neale summarised it in the blog comments: <b>&ldquo;the cipher was simply random letters and numbers. The only thing of importance was how many letters and numbers were in the image&rdquo;</b>, and the puzzle has a religious theme. The image holds <b>105 letters + 49 digits = 154 characters</b>.</p>
<p>A second, real cipher was shown in the same video: the &ldquo;P.S. Clue&rdquo; at about 2:46. Blog commenter <b>YeS</b> decrypted it as a <b>Beaufort cipher with key BOXENTRIQ</b>. I re-ran that decryption and it is correct: <i>&ldquo;Computers will not help you with this one. Stop thinking so logically. Solving the poem may help though.&rdquo;</i></p>
<p>My own tests agree with &ldquo;random&rdquo;. The block has a flat 36-symbol IC (0.0267, where uniform random gives 0.0278 and English 0.07). It cannot be a Playfair (same-symbol digraphs appear in both alignments). Every periodic polyalphabetic reading is ruled out by column IC against English windows (P &lt; 1/3000 at periods 1, 5 and 7). Calibrated Vigen&egrave;re, Beaufort and variant hill-climbs over two 36-symbol alphabets recover a planted ENDGAME control completely, but give only noise-level scores on the real text. The keys PS, ENDGAME, BOXENTRIQ and Y give nothing either.</p>
<p><b>Not recoverable:</b> the End Game video and both solution videos have been deleted (no Wayback copy). So the poem and the exact religious reference the creator drew from the count are lost. Only Neale&rsquo;s summary survives.</p>
</div>

<h2 id="toc">Contents</h2>
<ul class="toc">
<li><a href="#origin">1. Origin: what &ldquo;End Game&rdquo; is</a></li>
<li><a href="#sources">2. Sources &amp; credits</a></li>
<li><a href="#transcription">3. Transcription &amp; counts</a></li>
<li><a href="#visualizer">4. Visualizer (letters/digits, repeats, period-7 grid)</a></li>
<li><a href="#clue">5. The P.S. clue: Beaufort BOXENTRIQ (verified)</a></li>
<li><a href="#keytable">6. Full key table (Beaufort BOXENTRIQ)</a></li>
<li><a href="#solution">7. The creator&rsquo;s solution</a></li>
<li><a href="#tests">8. Verification that the block has no plaintext</a></li>
<li><a href="#comments">9. Comment thread (all 9 comments)</a></li>
<li><a href="#tool">10. Encoder / decoder</a></li>
<li><a href="#lost">11. What could not be recovered</a></li>
<li><a href="#files">12. Files</a></li>
</ul>

<h2 id="origin">1. Origin: what &ldquo;End Game&rdquo; is</h2>
<ul>
<li><b>End Game</b> was a YouTube channel of unknown authorship. When Schmeh wrote about it on 27 Dec 2021 it was 12 days old and had one video, which his post embedded: <code>youtube.com/watch?v=fS6OFggPVEE</code>. The video talked about the US space program, the Moon landings, John F. Kennedy and the Wright brothers. It showed the &ldquo;P.S.&rdquo; cryptogram from 1:24 and a separate &ldquo;P.S. Clue&rdquo; text at about 2:46. Some binary strings in the video announced (per Neale) that the solution would be released on <b>31 Dec 2021</b>, and the creator did publish a two-part solution then.</li>
<li>The puzzle reached Schmeh through <b>Neale Murden</b>, a reader of <i>Codebreaking: A Practical Guide</i> (Schmeh &amp; Elonka Dunin). Neale runs the <a href="https://www.youtube.com/channel/UCsaFh2tdR2xMB4bDc3V0RXw/videos">&ldquo;YNP Solve&rdquo;</a> YouTube channel about the Forrest Fenn treasure. He suspected a Fenn connection and posted several analyses there, which are no longer listed.</li>
<li>It is <b>not</b> James Frey&rsquo;s 2014 <i>Endgame</i> book/ARG. Schmeh blogged about that one in 2014 (<a href="https://scienceblogs.de/klausis-krypto-kolumne/2014/11/25/krypto-raetsel-gewinnen-sie-500-000-us-dollar-und-fuenf-smartphones/">post</a>) and says he sees no connection. It is also not a chess endgame (see the chestega note in &sect;9). From the creator&rsquo;s solution, &ldquo;End Game&rdquo; points to a religious, end-times theme. That is Neale&rsquo;s summary, since the video is gone.</li>
<li>No follow-up post on Schmeh&rsquo;s blogs mentions the puzzle again. I searched all 1,634 Klausis posts, the pages and the klausschmeh/Pelling archives for &ldquo;End Game&rdquo;, &ldquo;Neale&rdquo;, &ldquo;PMYMX&rdquo;. The only later mention of Neale Murden is an unrelated 2022 post about the Australian coin.</li>
</ul>

<h2 id="sources">2. Sources &amp; credits</h2>
<table>
<tr><th>Who</th><th>Role</th><th>Where</th></tr>
<tr><td>Anonymous creator, YouTube channel &ldquo;End Game&rdquo;</td><td>made the video, the P.S. cryptogram, the P.S. clue and the two-part solution</td><td>video <code>fS6OFggPVEE</code>; solution Part 1 <code>AahqHlkbRqI</code>, Part 2 <code>kJbF8cBtV7U</code> (all deleted)</td></tr>
<tr><td>Klaus Schmeh</td><td>blog author; posted the cryptogram and the hypotheses (key PS, key ENDGAME, red letter as a hint)</td><td><a href="https://scienceblogs.de/klausis-krypto-kolumne/2021/12/27/das-end-game-kryptogramm/">German post</a> &middot; <a href="https://scienceblogs.de/klausis-krypto-kolumne/the-end-game-cryptogram/">English version</a> (comments only on the German post) &middot; image <a href="https://scienceblogs.de/klausis-krypto-kolumne/files/2021/12/PS-Cryptogramm.png">PS-Cryptogramm.png</a></td></tr>
<tr><td>Neale Murden (&ldquo;YNP Solve&rdquo;)</td><td>found the puzzle and supplied the transcription; ran CrypTool&rsquo;s <a href="https://www.cryptool.org/en/cto/ncid">NCID</a> (&ldquo;polyalphabetic&rdquo;); read the release date from the binary; relayed the creator&rsquo;s solution</td><td>blog comments; <a href="https://www.youtube.com/channel/UCsaFh2tdR2xMB4bDc3V0RXw/videos">YouTube channel</a></td></tr>
<tr><td>YeS (blog commenter)</td><td><b>solved the P.S. clue</b> (Beaufort, key boxentriq)</td><td><a href="https://scienceblogs.de/klausis-krypto-kolumne/2021/12/27/das-end-game-kryptogramm/#comment-1749635">comment 1749635</a></td></tr>
<tr><td>Matthew Brown</td><td>Kasiski: period 7 / ENDGAME</td><td><a href="https://scienceblogs.de/klausis-krypto-kolumne/2021/12/27/das-end-game-kryptogramm/#comment-1749616">comment 1749616</a></td></tr>
<tr><td>Thomas</td><td>6&times;6 Playfair idea</td><td><a href="https://scienceblogs.de/klausis-krypto-kolumne/2021/12/27/das-end-game-kryptogramm/#comment-1749602">comment 1749602</a></td></tr>
<tr><td>BE</td><td><i>Endgame</i> book-series idea (<a href="https://www.epicreads.com/blog/everything-you-need-to-know-about-the-endgame-series/">link</a>)</td><td><a href="https://scienceblogs.de/klausis-krypto-kolumne/2021/12/27/das-end-game-kryptogramm/#comment-1749591">comment 1749591</a></td></tr>
<tr><td>mjw (Michael)</td><td>cryptic verse about the missing/red Y</td><td><a href="https://scienceblogs.de/klausis-krypto-kolumne/2021/12/27/das-end-game-kryptogramm/#comment-1749619">comment 1749619</a></td></tr>
<tr><td>Elonka Dunin</td><td>mentioned as co-author of <a href="https://codebreaking-guide.com/">Codebreaking: A Practical Guide</a></td><td></td></tr>
</table>
<p class="small">The comment thread came from the WordPress REST API (<code>/klausis-krypto-kolumne/wp-json/wp/v2/comments?post=26343</code>; the English page 26352 has none). Raw copies are in <code>src/</code>.</p>

<h2 id="transcription">3. Transcription &amp; counts</h2>
<p>Screenshot from the video, as published by Schmeh (&ldquo;Quelle/Source: End Game&rdquo;):</p>
<p><img class="src" src="img/PS-Cryptogramm.png" alt="Green italic serif text on black: heading P.S. and five lines of capital letters and digits, one Y in red"></p>
<p>Neale Murden&rsquo;s transcription, which I checked glyph by glyph against 2&times; crops of the image. Letter O (round, wide) and digit 0 (narrow) are distinct in this font, as are I and the flagged digit 1. The <span style="color:#d00;font-weight:bold">Y</span> at line 3, position 11 (character 70 of 154) is red.</p>
<pre style="font-size:1em">__CT__</pre>
<p>Because the creator says the <i>number</i> of letters and numbers is what matters, here are the counts. Lines are centred in a proportional font, so their lengths differ.</p>
<table>
<tr><th>line</th><th>text</th><th>chars</th><th>letters</th><th>digits</th></tr>
__COUNTS__
</table>
<p class="small">All 26 letters and all 10 digits occur. The most frequent symbols are E&times;9, X&times;8, then M, 5 and W&times;7. The digits sum to 231. Counted with the heading &ldquo;P.S.&rdquo;, the image holds 107 letters. Without the red Y, the block has 153 characters. I could not check which count the creator used, or which Bible reference it pointed to (see <a href="#lost">&sect;11</a>).</p>

<h2 id="visualizer">4. Visualizer</h2>
<div class="ctl tool">
<label><input type="radio" name="vm" value="lines" checked> original lines</label>
<label><input type="radio" name="vm" value="p7"> rows of 7 (period-7 view)</label>
<label><input type="radio" name="vm" value="p14"> rows of 14</label>
<label><input type="checkbox" id="vrep" checked> highlight repeats (N45E, XET)</label>
<span class="small">green = letter, amber = digit, red = the red Y</span>
<div style="margin-top:.6em"><div id="grid" class="grid"></div></div>
<div id="vinfo" class="small" style="margin-top:.4em"></div>
</div>
<p class="small">In the period-7 view, both N45E occurrences and both XET occurrences fall in the same columns, because 35 and 28 are multiples of 7. That is what led Matthew Brown to period 7. The columns still have no English-like statistics (&sect;8.3).</p>

<h2 id="clue">5. The P.S. clue: Beaufort, key BOXENTRIQ (verified)</h2>
<p>At about 2:46 the video showed a second text headed &ldquo;&lsquo;P.S.&rsquo; Clue:&rdquo;, as transcribed by blog commenter YeS:</p>
<pre style="font-size:1em">__CLUECT__</pre>
<p>YeS decrypted it as a Beaufort cipher (plain = key &minus; cipher mod 26) with key <b>BOXENTRIQ</b>. The key runs on across letters only, and spaces and punctuation pass through. The key is a joke: <i>Boxentriq</i> is a well-known online cipher-identification and solving site, and the message says computers will not help. I re-ran the decryption (<code>work/clue_beaufort.py</code>, output in <code>results/clue_beaufort.txt</code>):</p>
__ALIGN__
<pre style="font-size:1.05em">__CLUEPT__</pre>
<p class="small">Check: if the key restarts at each line, only the first line decrypts and lines 2&ndash;3 become gibberish. So the key runs continuously, as YeS found.</p>

<h2 id="keytable">6. Full key table (Beaufort, key BOXENTRIQ)</h2>
<p>Beaufort is its own inverse, so one table gives both cipher&rarr;plain and plain&rarr;cipher. Each row is one key letter. Column header = ciphertext letter (or plaintext letter); cell = the plaintext letter (or ciphertext letter). Key letter <i>k</i> is used at letter positions <i>i</i> with <i>i</i> mod 9 = index of <i>k</i> in BOXENTRIQ.</p>
<table class="key">
__BEAU__
</table>
<p>The 154-character P.S. block has <b>no key table</b>. According to its creator it is random filler with no symbol&rarr;letter mapping, and &sect;8 finds no mapping either.</p>

<h2 id="solution">7. The creator&rsquo;s solution</h2>
<p>The creator posted the solution in two YouTube videos, Part 1 (<code>AahqHlkbRqI</code>, linked by Neale on 29 Dec 2021) and Part 2 (<code>kJbF8cBtV7U</code>, 31 Dec 2021). Both are now deleted. Neale&rsquo;s summary of Part 2 is the only surviving record (<a href="https://scienceblogs.de/klausis-krypto-kolumne/2021/12/27/das-end-game-kryptogramm/#comment-1749836">comment 1749836</a>):</p>
<blockquote><i>&ldquo;According to the video, the cipher was simply random letters and numbers. The only thing of importance was how many letters and numbers were in the image. It seems the puzzle is a religious theme.&rdquo;</i></blockquote>
<p>This fits the decoded clue (&ldquo;Computers will not help you &hellip; Stop thinking so logically &hellip; Solving the poem may help&rdquo;). The block was a decoy to be counted, not decrypted, and the meaning was in a poem shown in the video. The poem was never transcribed in any source I could find. The count is 105 letters + 49 digits = 154 characters (&sect;3).</p>

<h2 id="tests">8. Verification that the block has no plaintext</h2>
<p>Script <code>work/analyze.py</code>. Full log: <code>results/analysis.txt</code>. Best trial decryptions: <code>results/candidates.txt</code>, all noise. The English control windows came from the KJV Bible (Project Gutenberg #10, not stored in the repo).</p>
<h3>8.1 Frequencies and repeats</h3>
<ul>
<li>IC over the 36 symbols = <b>0.0267</b>. Uniform random 154-character strings give 0.0278 &plusmn; 0.0015 (P(IC &ge; observed) = 0.75). English, and any monoalphabetic or transposed English, gives about 0.066&ndash;0.070. The symbol distribution is flat.</li>
<li>There are 3 repeated trigrams (N45, 45E, XET) and 1 repeated 4-gram (N45E). That is <i>more</i> than uniform random predicts (P = 0.003 and 0.006 in 20,000 random trials). A computer random generator would rarely repeat chunks like this, but a person typing &ldquo;random&rdquo; characters by hand often does (&ldquo;N45E&rdquo;, &ldquo;XET4O&rdquo; / &ldquo;XET5O&rdquo;). A periodic cipher could also cause such repeats, but &sect;8.3 and &sect;8.4 rule that out.</li>
</ul>
<h3>8.2 Playfair (6&times;6) is impossible</h3>
<p>A Playfair never produces a ciphertext digraph of two identical symbols. Pairing from character 0 puts QQ (38), GG (72), VV (148) and 33 (150) inside digraphs. Pairing from character 1 puts YY (89) inside one. So no Playfair, in either alignment and with any 6&times;6 square.</p>
<h3>8.3 Periodic polyalphabetic (any alphabets) ruled out by column IC</h3>
<p>For any periodic substitution (Vigen&egrave;re, Beaufort, Quagmire, Porta, mixed alphabets &hellip;) the average column IC equals the plaintext&rsquo;s column IC, whatever the alphabets. I measured it on 3,000 random 154-letter English windows:</p>
<table>
<tr><th>period</th><th>observed column IC</th><th>English windows (mean &plusmn; sd)</th><th>P(English &le; observed)</th><th>random 36-symbol (mean &plusmn; sd)</th></tr>
<tr><td>1</td><td>0.0267</td><td>0.0696 &plusmn; 0.0062</td><td>&lt; 1/3000</td><td>0.0278 &plusmn; 0.0015</td></tr>
<tr><td>5</td><td>0.0307</td><td>0.0703 &plusmn; 0.0087</td><td>&lt; 1/3000</td><td>0.0278 &plusmn; 0.0034</td></tr>
<tr><td>7</td><td>0.0359</td><td>0.0710 &plusmn; 0.0098</td><td>&lt; 1/3000</td><td>0.0278 &plusmn; 0.0041</td></tr>
<tr><td>14</td><td>0.0455</td><td>0.0709 &plusmn; 0.0126</td><td>0.010</td><td>0.0279 &plusmn; 0.0060</td></tr>
</table>
<p>Period 7 is a little above random (z = +2.0), because the N45E and XET repeats line up in its columns. It is still far below any enciphered English.</p>
<h3>8.4 Calibrated hill-climb over 36-symbol alphabets</h3>
<p>Setup: Vigen&egrave;re, Beaufort and variant Beaufort, each with alphabet A&ndash;Z0&ndash;9 and with 0&ndash;9A&ndash;Z, periods 1&ndash;12 and 14. Coordinate-ascent hill-climb with 4 restarts. Score = mean AZdecrypt 4-gram log value (jarlve reddit table), with any quadgram containing a digit scored 0.</p>
<ul>
<li><b>Planted controls</b> (JFK&rsquo;s 1962 Moon speech, 154 characters, enciphered with 36-symbol Vigen&egrave;re key ENDGAME): key recovered exactly, 100% of plaintext correct, score 179.7 letters-only and 155.3 with digits in the plaintext.</li>
<li><b>Null controls</b> (random 36-symbol strings, same attack): best scores 30&ndash;90, rising with period (overfitting).</li>
<li><b>Real cryptogram</b>: best scores 35&ndash;95 at every period, variant and alphabet. That is inside the random-string range and far below the planted English. Nothing reads.</li>
</ul>
<h3>8.5 Fixed keys from the post and comments</h3>
<p>Keys PS, ENDGAME, BOXENTRIQ, Y, ENDGAMEPS and PSENDGAME were tried with Vigen&egrave;re, Beaufort and variant Beaufort over both 36-symbol alphabets, and as a letters-only Vigen&egrave;re with digits passed through. Best score 37 (English &ge; 155). Nothing reads.</p>
<details><summary>Full analysis log (scores and keys only)</summary>
<pre>__ANALYSIS__</pre></details>

<h2 id="comments">9. Comment thread (all 9 comments, German post)</h2>
<table>
<tr><th>date (UTC+1)</th><th>author</th><th>comment</th><th>notes / my check</th></tr>
__COMMENTS__
</table>

<h2 id="tool">10. Encoder / decoder</h2>
<div class="tool">
<p><b>Text</b> (pre-filled with the P.S. clue; paste the 154-character block to experiment with it):</p>
<textarea id="tin" rows="4">__CLUECT__</textarea>
<p>
Key <input type="text" id="tkey" value="BOXENTRIQ" size="16">
Cipher <select id="tvar"><option value="beau" selected>Beaufort (P = K &minus; C)</option><option value="vig">Vigen&egrave;re (P = C &minus; K)</option><option value="var">variant Beaufort (P = C + K)</option></select>
Alphabet <select id="talpha"><option value="ABCDEFGHIJKLMNOPQRSTUVWXYZ" selected>A&ndash;Z (others pass through)</option><option value="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789">A&ndash;Z0&ndash;9 (36)</option><option value="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ">0&ndash;9A&ndash;Z (36)</option></select>
<label><input type="checkbox" id="trestart"> restart key on each line</label>
<button id="tgo">Decrypt</button> <button id="tenc">Encrypt</button> <button id="tblock">Load P.S. block</button>
</p>
<pre id="tout"></pre>
<p class="small">Decrypt applies the formula shown. Encrypt applies its inverse (Beaufort is self-inverse). The key advances only on characters in the chosen alphabet. Letter case is preserved.</p>
</div>

<h2 id="lost">11. What could not be recovered</h2>
<div class="warn">
<ul>
<li><b>The videos.</b> <code>fS6OFggPVEE</code>, <code>AahqHlkbRqI</code> and <code>kJbF8cBtV7U</code> all return &ldquo;This video is unavailable&rdquo;. oEmbed says Not Found and every thumbnail is 404. The original has no Wayback capture. The two solution pages were captured only in 2024 (Google bot-wall redirect) and 2025 (already &ldquo;Video unavailable&rdquo;). filmot.com sits behind Cloudflare. Web searches found no re-upload, transcript or write-up. Details: <code>results/video_availability.txt</code>.</li>
<li><b>Neale&rsquo;s analyses</b> on the YNP Solve channel no longer turn up in a channel search for &ldquo;end game&rdquo;, &ldquo;cipher&rdquo;, &ldquo;puzzle&rdquo; or &ldquo;cryptogram&rdquo;.</li>
<li><b>The poem</b> (&ldquo;Solving the poem may help&rdquo;) and <b>the binary strings</b> were never transcribed in public.</li>
<li><b>The religious reference</b> the creator took from the count is unknown. The candidates are 154 (all characters), 105 + 49 (letters + digits), 153 without the red Y (the 153 fish of John 21:11, the classic Bible number puzzle), and per-line letter/digit pairs (21/9, 24/5, 18/14, 21/9, 21/12). Without the poem these are guesses, and I do not present any of them as the answer.</li>
</ul>
</div>

<h2 id="files">12. Files</h2>
<ul>
<li><code>index.html</code>: this report, generated by <code>work/build_report.py</code></li>
<li><code>img/PS-Cryptogramm.png</code>: Schmeh&rsquo;s screenshot of the video (1582&times;724)</li>
<li><code>img/thumb_panel.png</code>: thumbnail panel (cryptogram, decoded clue, counts), made by <code>work/make_thumb.py</code></li>
<li><code>src/post_de.html</code>, <code>src/post_en.html</code>: the German and English blog pages (fetched 2026-12-14)</li>
<li><code>src/post_26343.json</code>, <code>src/page_26352_en.json</code>: the same from the WordPress REST API</li>
<li><code>src/comments_de.json</code>, <code>src/comments_en.json</code>: the comment threads (9 and 0 comments)</li>
<li><code>work/ct.txt</code>: transcription (5 lines)</li>
<li><code>work/clue_beaufort.py</code> &rarr; <code>results/clue_beaufort.txt</code>: verification of YeS&rsquo;s Beaufort decryption</li>
<li><code>work/analyze.py</code> &rarr; <code>results/analysis.txt</code>, <code>results/candidates.txt</code>: statistics, controls, attacks (run as <code>python3 -I work/analyze.py &lt;english.txt&gt;</code>; needs numpy and the AZdecrypt 4-gram table)</li>
<li><code>results/video_availability.txt</code>: what was checked for the deleted videos</li>
</ul>

<script>
(function () {
  var LINES = __LINESJSON__;
  var CT = LINES.join('');
  var RED = 69;
  var REP = [[27, 4, 'hl1'], [62, 4, 'hl1'], [79, 3, 'hl2'], [107, 3, 'hl2']];
  function cls(i) {
    var c = CT[i], s = 'cell';
    if (/[0-9]/.test(c)) s += ' dig';
    if (i === RED) s += ' red';
    if (document.getElementById('vrep').checked) {
      for (var r = 0; r < REP.length; r++) { if (i >= REP[r][0] && i < REP[r][0] + REP[r][1]) s += ' ' + REP[r][2]; }
    }
    return s;
  }
  function draw() {
    var mode = document.querySelector('input[name=vm]:checked').value;
    var rows = [];
    if (mode === 'lines') { var p = 0; for (var l = 0; l < LINES.length; l++) { rows.push([p, LINES[l].length]); p += LINES[l].length; } }
    else { var w = mode === 'p7' ? 7 : 14; for (var s = 0; s < CT.length; s += w) rows.push([s, Math.min(w, CT.length - s)]); }
    var h = '';
    for (var r = 0; r < rows.length; r++) {
      h += '<div class="row">';
      for (var i = rows[r][0]; i < rows[r][0] + rows[r][1]; i++) h += '<span class="' + cls(i) + '" title="#' + (i + 1) + '">' + CT[i] + '</span>';
      h += '</div>';
    }
    document.getElementById('grid').innerHTML = h;
    var nl = CT.replace(/[^A-Z]/g, '').length, nd = CT.replace(/[^0-9]/g, '').length;
    document.getElementById('vinfo').textContent = CT.length + ' characters: ' + nl + ' letters, ' + nd + ' digits. Blue = N45E (positions 28 and 63, distance 35); purple = XET (80 and 108, distance 28). Hover a cell for its position.';
  }
  var radios = document.querySelectorAll('input[name=vm]');
  for (var i = 0; i < radios.length; i++) radios[i].addEventListener('change', draw);
  document.getElementById('vrep').addEventListener('change', draw);
  draw();

  function crypt(enc) {
    var text = document.getElementById('tin').value;
    var alpha = document.getElementById('talpha').value, m = alpha.length;
    var key = document.getElementById('tkey').value.toUpperCase().split('').filter(function (c) { return alpha.indexOf(c) >= 0; });
    var v = document.getElementById('tvar').value, restart = document.getElementById('trestart').checked;
    if (!key.length) { document.getElementById('tout').textContent = 'key has no characters from the chosen alphabet'; return; }
    var out = '', j = 0;
    for (var i = 0; i < text.length; i++) {
      var ch = text[i], up = ch.toUpperCase(), c = alpha.indexOf(up);
      if (ch === '\n' && restart) j = 0;
      if (c < 0) { out += ch; continue; }
      var k = alpha.indexOf(key[j % key.length]); j++;
      var p;
      if (v === 'beau') p = ((k - c) % m + m) % m;
      else if (v === 'vig') p = enc ? (c + k) % m : ((c - k) % m + m) % m;
      else p = enc ? ((c - k) % m + m) % m : (c + k) % m;
      var o = alpha[p];
      out += (ch !== up) ? o.toLowerCase() : o;
    }
    document.getElementById('tout').textContent = out;
  }
  document.getElementById('tgo').addEventListener('click', function () { crypt(false); });
  document.getElementById('tenc').addEventListener('click', function () { crypt(true); });
  document.getElementById('tblock').addEventListener('click', function () {
    document.getElementById('tin').value = LINES.join('\n');
    document.getElementById('talpha').selectedIndex = 1;
    document.getElementById('tvar').value = 'vig';
    document.getElementById('tkey').value = 'ENDGAME';
    crypt(false);
  });
  crypt(false);
})();
</script>
</body></html>
'''
page = (PAGE.replace('__CT__', esc('\n'.join(LINES)))
            .replace('__COUNTS__', COUNTS)
            .replace('__CLUECT__', esc('\n'.join(CLUE_CT)))
            .replace('__CLUEPT__', esc('\n'.join(CLUE_PT)))
            .replace('__ALIGN__', ALIGN)
            .replace('__BEAU__', BEAU)
            .replace('__ANALYSIS__', esc(ANALYSIS))
            .replace('__COMMENTS__', COMMENTS)
            .replace('__LINESJSON__', json.dumps(LINES)))
assert '{{' not in page and '{%' not in page, 'Liquid-unsafe sequence'
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(page)
print('wrote index.html', len(page), 'bytes')
