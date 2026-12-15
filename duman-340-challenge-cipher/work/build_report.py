# Builds ../index.html (self-contained report) from the work files.
import json, collections, html, os, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
cipher_lines = [l.strip() for l in open('cipher.txt')]
C = ''.join(cipher_lines)
PT = open('plaintext.txt').read().strip()
KEY = [10, 49, 51, 29, 26, 25]
M = 57
H1 = [(ord(x) - 65 - KEY[i % 6]) % M for i, x in enumerate(C)]
H1KEY = {}
for s, p in zip(H1, PT):
    assert H1KEY.setdefault(s, p) == p
H1KEYSTR = ''.join(H1KEY[s] for s in range(44))
test_lines = [l.strip() for l in open('test_cipher_2012-09-10.txt')]
test_sol = open('../results/test2012_solve.txt').read().split('\n')[1][6:].strip()
E = html.escape

# ---------- tables ----------
def h1_table():
    def half(a, b):
        r1 = ''.join(f'<td><code>{E(chr(65+s))}</code><br><small>{s}</small></td>' for s in range(a, b))
        r2 = ''.join(f'<td><b>{H1KEY[s].upper()}</b></td>' for s in range(a, b))
        return f'<table class="key"><tr><th>H1 symbol<br><small>number</small></th>{r1}</tr><tr><th>plain</th>{r2}</tr></table>'
    return half(0, 22) + half(22, 44)

def letter_table():
    inv = collections.defaultdict(list)
    for s in range(44):
        inv[H1KEY[s]].append(s)
    cnt = collections.Counter(PT)
    rows = []
    for l in sorted(inv):
        syms = ' '.join(f'<code>{E(chr(65+s))}</code>({s})' for s in inv[l])
        rows.append(f'<tr><td><b>{l.upper()}</b></td><td>{cnt[l]}</td><td>{len(inv[l])}</td><td>{syms}</td></tr>')
    missing = [chr(c) for c in range(97, 123) if chr(c) not in inv]
    return ('<table class="data"><tr><th>letter</th><th>occurrences</th><th>homophones</th><th>H1 symbols (number), used in this cyclic order</th></tr>'
            + ''.join(rows) + f'<tr><td colspan="4"><small>Not in the plaintext, so no symbol: {", ".join(m.upper() for m in missing)}</small></td></tr></table>')

def column_tables():
    # cipher char -> letter for each of the 6 columns (position mod 6)
    head = '<tr><th>cipher<br>symbol</th>' + ''.join(f'<th class="c{a}">col {a}<br><small>+{KEY[a]}</small></th>' for a in range(6)) + '</tr>'
    body = []
    used = [set(C[i] for i in range(a, len(C), 6)) for a in range(6)]
    for v in range(M):
        ch = chr(65 + v)
        cells = []
        for a in range(6):
            h = (v - KEY[a]) % M
            if h < 44:
                l = H1KEY[h].upper()
                cls = 'u' if ch in used[a] else 'nu'
                cells.append(f'<td class="{cls}">{l}<small>{h}</small></td>')
            else:
                cells.append('<td class="na">&middot;</td>')
        body.append(f'<tr><td><code>{E(ch)}</code> <small>{v}</small></td>' + ''.join(cells) + '</tr>')
    return '<table class="cols">' + head + ''.join(body) + '</table>'

def letter_to_cipher():
    rows = []
    inv = collections.defaultdict(list)
    for s in range(44):
        inv[H1KEY[s]].append(s)
    head = '<tr><th>plain</th>' + ''.join(f'<th class="c{a}">col {a} (+{KEY[a]})</th>' for a in range(6)) + '</tr>'
    for l in sorted(inv):
        cells = []
        for a in range(6):
            cells.append('<td>' + ' '.join(f'<code>{E(chr(65 + (s + KEY[a]) % M))}</code>' for s in inv[l]) + '</td>')
        rows.append(f'<tr><td><b>{l.upper()}</b></td>' + ''.join(cells) + '</tr>')
    return '<table class="data">' + head + ''.join(rows) + '</table>'

def period_table():
    rows = []
    for line in open('../results/period_coincidence_z.txt'):
        p, s, r, z = line.split()[:4]
        p = int(p); z = float(z)
        if p > 40: break
        bar = '&#9608;' * max(0, int(round(z * 2)))
        mark = ' class="hl"' if p % 6 == 0 else ''
        rows.append(f'<tr{mark}><td>{p}</td><td>{s}</td><td>{z:+.2f}</td><td class="bar">{bar}</td></tr>')
    return '<table class="data small"><tr><th>distance multiple of p</th><th>same-symbol pairs</th><th>z vs. all pairs</th><th></th></tr>' + ''.join(rows) + '</table>'

def window_table():
    line = open('../results/window_width_by_period.txt').readline().split()[1:]
    cells = []
    for t in line:
        p, rest = t.split(':'); w, m = rest.rstrip(')').split('(')
        hl = ' class="hl"' if int(w) <= 48 else ''
        cells.append(f'<td{hl}>{p}</td><td{hl}>{w}</td><td{hl}>{m}</td>')
    rows = ''.join(f'<tr>{c}</tr>' for c in cells)
    return '<table class="data small"><tr><th>period p</th><th>widest column window</th><th>random text (mean)</th></tr>' + rows + '</table>'

# ---------- the page ----------
plain_pretty = ("&hellip;[any t]<b>hing have preserved the windows, but the strong lattice wires placed on the outside, against accidents in travelling. "
                "I saw the water ooze in at several crannies, although the leaks were not considerable, and I endeavoured to stop them as well as I could. "
                "I was not able to lift up the roof of my closet, which otherwise I certainly should have done, and sat on the top of it; where I might at least "
                "preserve myself some hours l</b>[onger, than by being shut up (as I may call it) in the hold.]")

data_js = json.dumps({'cipher': C, 'plain': PT, 'key': KEY, 'h1key': H1KEYSTR, 'M': M})

page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Duman's 2012 "Try this 340 example" challenge cipher &mdash; solved</title>
<style>
body{{font-family:Georgia,"Times New Roman",serif;max-width:1100px;margin:0 auto;padding:18px 22px 60px;background:#fbf8f1;color:#222;line-height:1.5}}
h1{{font-size:1.7em;margin:.2em 0}} h2{{border-bottom:2px solid #d8cfbd;padding-bottom:3px;margin-top:1.8em}} h3{{margin-bottom:.3em}}
code,pre,.mono{{font-family:Menlo,Consolas,monospace}} pre{{background:#fff;border:1px solid #e2d9c6;padding:10px;overflow-x:auto;font-size:14px}}
.result{{background:#eef6ee;border:2px solid #7fb07f;border-radius:8px;padding:12px 18px}}
.note{{background:#fff7e0;border-left:4px solid #e0b040;padding:8px 12px;margin:10px 0}}
table{{border-collapse:collapse;margin:8px 0}} td,th{{border:1px solid #d9cfbb;padding:3px 6px;text-align:center;vertical-align:top}}
th{{background:#efe8da}} table.data td:last-child{{text-align:left}} table.small{{font-size:13px}}
table.key td{{font-family:Menlo,monospace;min-width:22px}} table.key small{{color:#888;font-size:10px}}
table.cols{{font-family:Menlo,monospace;font-size:13px}} table.cols td small{{color:#999;font-size:9px;margin-left:2px}}
table.cols td.na{{color:#ccc}} table.cols td.nu{{color:#aaa}} tr.hl td,td.hl{{background:#fde9c8;font-weight:bold}}
td.bar{{text-align:left;color:#c0392b;font-size:11px}}
.c0{{color:#c0392b}} .c1{{color:#2471a3}} .c2{{color:#1e8449}} .c3{{color:#b9770e}} .c4{{color:#7d3c98}} .c5{{color:#117a65}}
#grid{{display:grid;grid-template-columns:repeat(17,30px);gap:2px;font-family:Menlo,monospace;font-size:17px;margin:8px 0}}
#grid div{{background:#fff;border:1px solid #e5ded0;text-align:center;height:30px;line-height:30px;cursor:default}}
#grid div.sel{{outline:2px solid #222}} #grid div.same{{background:#ffe9a8}}
#info{{font-family:Menlo,monospace;font-size:13px;min-height:2.6em;background:#fff;border:1px solid #e2d9c6;padding:6px}}
textarea,input[type=text]{{font-family:Menlo,monospace;font-size:13px;width:100%;box-sizing:border-box}}
button{{font-size:14px;margin:4px 4px 4px 0}} .flex{{display:flex;gap:18px;flex-wrap:wrap}} .flex>div{{flex:1;min-width:300px}}
img{{max-width:100%}} small.mut{{color:#777}}
</style></head><body>
<h1>Duman&rsquo;s &ldquo;Try this 340 example&rdquo; (2012) &mdash; solved</h1>
<p><small class="mut">zodiackillerfacts.com forum, topic 1472 (Z340 sub-forum), posted 25 Sep 2012 by <b>Duman</b> (Daniels Umanovskis). Report written 2026-12-14.</small></p>

<div class="result">
<h3 style="margin-top:4px">Result</h3>
<p><b>Plaintext</b> (340 letters, starting and ending mid-word), from Jonathan Swift, <i>Gulliver&rsquo;s Travels</i> (1726), Part II &ldquo;A Voyage to Brobdingnag&rdquo;, Chapter VIII &mdash; Gulliver&rsquo;s box adrift on the sea:</p>
<p style="font-size:1.05em">{plain_pretty}</p>
<p><b>Method (&ldquo;homophonic with a twist&rdquo;):</b> (1) the text was enciphered with Duman&rsquo;s own homophonic program: 44 symbols <code>A</code>&ndash;<code>k</code>, handed out to the letters <i>in alphabetical order</i> (A gets 3 symbols, B 1, C 1, D 1, E 6, &hellip;), each letter cycling through its homophones in turn; (2) the twist: a <b>period-6 additive key</b> on the symbol numbers, modulo 57: cipher symbol = (H1 symbol + k<sub>i mod 6</sub>) mod 57, with <b>k = (10, 49, 51, 29, 26, 25)</b>, written as the 57 ASCII characters <code>A</code> (0) &hellip; <code>y</code> (56). So it is a homophonic cipher under a Vigen&egrave;re-style layer. The key reproduces all 340 ciphertext characters exactly, with no exceptions.</p>
<p><b>Status:</b> solved and reproduced byte for byte. In the archived thread nobody posted a solution, and Duman never revealed his method. In Dec 2012 he still called it &ldquo;the closest I could get to creating something with 340-like characteristics&rdquo;. As far as I can find, this is the first solution.</p>
</div>

<h2>1. The challenge</h2>
<p>On 25 Sep 2012 the forum member <b>Duman</b> opened the topic &ldquo;Try this 340 example&rdquo; in the 340-cipher section of Michael Butterfield&rsquo;s zodiackillerfacts.com forum:</p>
<blockquote class="note">I generated what I think is a fairly interesting 340-character cipher, seen below and broken up into lines for the sake of layout. It has a homophonic element but the process was more complex than that, with a twist. I am curious if you guys can have a good guess at how this was created. ZKD should be as incapable against this as it is against Zodiac&rsquo;s 340.</blockquote>
<pre>{E(chr(10).join(cipher_lines))}</pre>
<p>The thread has six posts in total. On 7 Oct Duman asked &ldquo;Doranchak, I take it this is not obvious? :)&rdquo;. On 8 Oct he said he hoped the construction was &ldquo;fairly hard to identify &hellip; and even harder to decrypt&rdquo;. <b>smithy</b> replied twice (9 and 12 Oct 2012). On 9 Oct Duman gave the rules:</p>
<blockquote class="note">The method I used to create this example is a twist, and is something that could be done with pen and paper, though it&rsquo;d take a couple of hours to go through the process. And it does not use any too advanced or modern knowledge. [&hellip;] Using homophonic encryption but adding some twist to the process. Not requiring a computer or any degree of automation &mdash; doable by hand. Not requiring knowledge of any advanced cryptography. [&hellip;] I&rsquo;ll reveal the method later of course.</blockquote>
<p>The thread ends there: the archive.org copy of 2015 and the Wayback captures of April 2016 both still show six posts. The method was never revealed. On 27 Dec 2012 (topic 1493, &ldquo;Informal Poll&rdquo;) Duman linked back to this topic: &ldquo;So far my only attempt that I would consider even remotely successful is <u>this one</u>, it is the closest I could get to creating something with 340-like characteristics.&rdquo;</p>
<p><b>Sources.</b> The original URL <code>http://www.zodiackillerfacts.com/forum/viewtopic.php?f=50&amp;t=1472</code> is dead. Copies:
the zodiackillerfacts-archive.org crawl of 10 Jun 2015 (<code>topics/viewtopic.php?&amp;t=1472</code>; saved as <a href="src/topic1472_archive2015.html"><code>src/topic1472_archive2015.html</code></a>);
the Wayback Machine capture <a href="http://web.archive.org/web/20160420022614/http://zodiackillerfacts.com/forum/viewtopic.php?f=50&amp;t=1472&amp;sid=0b650b35ed355966ba27e0e2c6470546">20160420022614</a>;
and a copy of the opening post in Dave Oranchak&rsquo;s notes, dated 8 Oct 2012. The parsed thread text is in <code>results/thread_1472.txt</code>.</p>

<h3>Who is Duman?</h3>
<p>Duman is <b>Daniels (&ldquo;Dan&rdquo;) Umanovskis</b>, a programmer (GitHub <a href="https://github.com/umanovskis">umanovskis</a>). He joined the forum on 21 May 2012 and opened &ldquo;Newcomer&rsquo;s thoughts on the 340&rdquo; (topic 1426). Duman is also the author of <b>zkdecrypto-lite</b>. On 15 Sep 2012 he announced it in topic 1470 (&ldquo;zkdecrypto-lite command-line utility&rdquo;, code.google.com/p/zkdecrypto-lite): ZKDecrypto with the GUI and the Windows-specific code removed, for running thousands of test ciphers from scripts. The evidence:</p>
<ul>
<li>Every source file of zkdecrypto-lite carries the header &ldquo;Copyright (C) 2012 Brax Sisco, Wesley Hopper, Michael Eaton, Daniels Umanovskis&rdquo; and describes the program as &ldquo;a lightweight, command-line hacked derivation of the 2010 version of ZKDecrypto&rdquo;. The commit history (GitHub export <a href="https://github.com/jh125486/zkdecrypto-lite">jh125486/zkdecrypto-lite</a>) is by &ldquo;DU&rdquo; / &ldquo;Daniels Umanovskis&rdquo; from 15 Sep 2012, plus two commits by Brax Sisco on 27&ndash;28 Sep 2012.</li>
<li>In July 2013 Duman wrote on the forum that &ldquo;the repository of lgp-decrypto is publicly available at https://github.com/umanovskis/lgp-decrypto&rdquo; (topic 1537, &ldquo;Playing with evolution&rdquo;). That repository is described as a genetic-programming tool that &ldquo;relies on zkdecrypto-lite&rdquo;.</li>
<li>Dave Oranchak&rsquo;s 18 Sep 2012 article on zodiackillerciphers.com (<code>?p=197</code>, <a href="http://web.archive.org/web/20221207232126/http://www.zodiackillerciphers.com/?p=197">Wayback</a>) says: &ldquo;Programmer Dan Umanovskis &hellip; hacked together a command-line version called zkdecrypto-lite&rdquo;.</li>
</ul>
<p>ZKDecrypto itself was not Duman&rsquo;s work. Its GPL header names Brax Sisco, Wesley Hopper and Michael Eaton. Dave&rsquo;s same article says &ldquo;zkdecrypto was originally a command-line program written by Brax Sisco, who worked with other programmers to add the user interface&rdquo;. In his September 2012 reply to Duman (kept in his notes) Dave also called it &ldquo;glurk&rsquo;s original zkdecrypto program&rdquo;, and zkdecrypto-lite has a commit titled &ldquo;glurk&rsquo;s changes&rdquo; three days before Brax Sisco&rsquo;s own commits. Together these suggest that the forum name <b>glurk</b> belongs to Brax Sisco, not to Wesley Hopper. That is an inference: I did not find glurk stating his name.</p>

<h2>2. Transcription</h2>
<p>The ciphertext is plain ASCII text, so there is nothing to read from an image: it was copied from the archived page and checked against Dave&rsquo;s 2012 copy (17 columns &times; 20 rows) with no differences. It has 340 characters and 57 distinct symbols, which are exactly the 57 consecutive ASCII characters <code>A</code> (65) to <code>y</code> (121). I number them 0&ndash;56. The index of coincidence is 0.0176 (&times;57 = 1.00): it is as flat as random text. One trigram repeats (<code>Zsx</code>, at positions 5 and 89) and there are 8 doubled symbols.</p>
<img src="img/cipher_and_plaintext.png" alt="17x20 ciphertext grid coloured by position mod 6 next to the decrypted plaintext grid">

<h2>3. How it was solved</h2>
<h3>3.1 Duman&rsquo;s own homophonic program (key clue)</h3>
<p>Two weeks earlier, on 10 Sep 2012 (topic 1426, page 2), Duman had posted the output of &ldquo;a small program to do homophonic encryption&rdquo; that he had just written. He posted it as a warning that words found in ciphertext are chance (&ldquo;VECKA &hellip; WARY &hellip; OHDR&rdquo;). It uses the same kind of symbols: 384 characters over the 48 consecutive ASCII characters <code>A</code>&ndash;<code>p</code>.</p>
<pre>{E(chr(10).join(test_lines))}</pre>
<p>It is a plain homophonic cipher. An AZdecrypt-style solver breaks it at once into a paragraph about Z340 pivots (&ldquo;so far we&rsquo;ve ignored the possibility that some cipher symbols may represent more than one plaintext letter &hellip;&rdquo;). The key in symbol order gives his program away:</p>
<pre>symbol  A B C D E F G H I J K L M N O P Q R S T U V W X Y Z [ \ ] ^ _ ` a b c d e f g h i j k l m n o p
letter  a a b c d e e e e e e e f g h h i i i i k l l m n n n o o o p p r r r s s s t t t t t u v w x y</pre>
<p>The homophones are <b>contiguous runs in alphabetical order of the letters</b>. Letters that do not occur get no symbol. Each letter&rsquo;s homophones are used <b>strictly in rotation</b>: E goes 5,6,7,8,9,10,11,5,6,&hellip; and A goes 0,1,0,1,&hellip;. The number of homophones follows a simple rule: avg = &lfloor;length/M&rfloor;, k = max(1, &lfloor;count/avg&rfloor;), and any symbols left over go to the largest remainders, ties to the more frequent letter. This rule reproduces his 2012-09-10 cipher <b>exactly</b>.</p>
<p>Because the homophones rotate, any two neighbouring symbols <i>s</i> and <i>s</i>+1 that belong to the same letter appear in perfectly alternating order through the text (s, s+1, s, s+1, &hellip;). Real output of this program shows about 34 such perfect alternations among its 57 neighbouring pairs; random text shows 0&ndash;2. The challenge ciphertext shows <b>0</b>. So whatever the twist was, it changed the symbol values.</p>

<h3>3.2 A period of 6</h3>
<p>The test that reveals the twist: count pairs of equal symbols whose distance is a multiple of <i>p</i>. Every multiple of 6 is in excess (z = +3.4 at 6, +3.6 at 12, +2.4 at 18, +2.2 at 24, +3.1 at 30, +3.1 at 36). Other periods show nothing. This is the signature of a polyalphabetic layer with period 6: equal H1 symbols stay equal only when they fall in the same column.</p>
<div class="flex"><div>{period_table()}</div>
<div><p>A second test is much sharper. Split the text into <i>p</i> columns (position mod <i>p</i>) and measure, in each column, the narrowest circular window of symbol numbers that holds all its values. If H1 uses only symbols 0&ndash;43 and each column is shifted by its own constant mod 57, then every column of the right period fits into a window of 44. In random text a column fills about 54 of the 57 values.</p>
{window_table()}
<p>At period 6 (and its multiples) every column fits in 41&ndash;44 consecutive values, with a gap of 13&ndash;16 unused values. That is impossible by chance, and it also shows the H1 alphabet has 44 symbols.</p></div></div>

<h3>3.3 The six shifts</h3>
<p>For a window of width W, each column has only a few shifts that move all its values into 0&hellip;W&minus;1: for W = 44 these are 3, 2, 3, 1, 4 and 4 shifts, so 288 candidate keys in total. Up to W = 48 there are 94,080. For every candidate I applied the key and counted perfect s/s+1 alternations, the fingerprint of the rotating program from 3.1. One key stands out at every W:</p>
<pre>k = (10, 49, 51, 29, 26, 25)   -> 21 perfect alternations (next-best key: 1)
null: same ciphertext with each column shuffled, best of all 10,800 W=46 keys: 2-3 alternations (10 shuffles)</pre>
<p>The result H1 = (cipher &minus; k<sub>i mod 6</sub>) mod 57 uses exactly the 44 values 0&ndash;43 (<code>A</code>&ndash;<code>k</code>).</p>

<h3>3.4 The homophonic layer</h3>
<p>H1 is now an ordinary homophonic cipher: 340 characters, 44 symbols. The AZdecrypt-style solver (5-gram table) solves it in a few seconds with score 17,001. The raw ciphertext gets only 14,055 (junk), and solved controls of this size score 16,300&ndash;17,300. The text was quickly identified as <i>Gulliver&rsquo;s Travels</i> II.8 (Project Gutenberg #829). The solver got 338 of 340 letters right. It swapped the two symbols that occur only once, K (symbol 19) and Z (symbol 43): &ldquo;LEAKS&rdquo; and &ldquo;OOZE&rdquo; settle them, and so does the alphabetical order of the key. With the source text lined up, every one of the 44 symbols maps to exactly one letter, and every letter&rsquo;s homophones rotate perfectly. Running the inferred program on the plaintext with M = 44 and adding the key gives <b>the posted ciphertext character for character</b> (<code>work/gen2.py</code>).</p>

<h3>3.5 Controls</h3>
<ul>
<li><b>Planted ciphers.</b> I made five ciphers the same way from other English text (44-symbol rotating alphabetical homophonic, random additive keys of period 5, 6 or 8 mod 57). The keyless pipeline (<code>work/attack.py</code>: period from window width, then shift enumeration with the alternation fingerprint, then solver) recovered all 5 keys exactly and all 5 plaintexts at 100% (<code>results/planted_controls.txt</code>).</li>
<li><b>Same-structure null.</b> Shuffling symbols within each column keeps every column&rsquo;s set of values, so the window analysis is unchanged, but the order is destroyed. The best key then gives 2&ndash;3 alternations instead of 21.</li>
<li><b>Baseline.</b> The solver run directly on the ciphertext gives 14,055 and gibberish, as Duman intended (&ldquo;ZKD should be as incapable against this as it is against Zodiac&rsquo;s 340&rdquo;).</li>
</ul>

<h3>3.6 Why this is the twist Duman had in mind</h3>
<p>In May 2012 Duman described an idea he wanted to try on paper (topic 1426, 23 May 2012): &ldquo;If plaintext is encrypted homophonically to give you ciphertext H1, you can apply a certain operation to it, call it T, to produce ciphertext H2. The crux here is, I&rsquo;m pretty sure H2 would not be breakable by zkdecrypto and, quite interestingly, applying the inverse of T on H2 would <i>not</i> give you H1 &mdash; it would give you another homophonic ciphertext, H3, that will, however, correspond to the same plain text.&rdquo; An additive periodic key on the symbol numbers fits this exactly. An attacker can find only the <i>relative</i> shifts between the columns. Undoing them gives H1 + c (mod 57) for an unknown constant c: a relabelled, but fully equivalent, homophonic ciphertext. It also fits his October rules. A pen-and-paper encipherer can do it with a table of 57 symbols and six numbers, in &ldquo;a couple of hours&rdquo; for the homophonic step plus the additions. Duman had also called a homophonic cipher with a different key per part of the text the most likely twist for the real 340 (&ldquo;the 340 is not encrypted with one key&rdquo;). His challenge is a periodic version of that idea.</p>

<h2>4. Full key</h2>
<h3>4.1 Layer 2: the period-6 shift (mod 57)</h3>
<table class="data"><tr><th>position mod 6</th>{''.join(f'<th class="c{a}">{a}</th>' for a in range(6))}</tr>
<tr><td>shift k (added to the H1 number)</td>{''.join(f'<td class="c{a}"><b>{KEY[a]}</b></td>' for a in range(6))}</tr>
<tr><td>as a symbol (0 = <code>A</code>)</td>{''.join(f'<td class="c{a}"><code>{E(chr(65+KEY[a]))}</code></td>' for a in range(6))}</tr></table>
<p><small class="mut">The shifts do not spell a keyword under any offset of the 57-symbol alphabet, so they were probably arbitrary numbers. Position 0 is the first character, <code>Y</code>.</small></p>
<h3>4.2 Layer 1: the homophonic key (44 symbols, alphabetical)</h3>
{h1_table()}
{letter_table()}
<h3>4.3 Combined: plaintext letter &rarr; ciphertext symbols, by column</h3>
{letter_to_cipher()}
<h3>4.4 Combined: every ciphertext symbol &rarr; letter, by column</h3>
<p><small class="mut">Each cell gives the letter and the H1 symbol number. Grey = possible but not used in this ciphertext; &middot; = impossible in that column (it would be H1 symbol 44&ndash;56).</small></p>
{column_tables()}

<h2>5. Interactive decoder, visualizer and encoder</h2>
<div class="flex"><div>
<h3>Decoder</h3>
<label>Ciphertext (characters <code>A</code>&ndash;<code>y</code>; spaces and line breaks are ignored)</label>
<textarea id="dc" rows="5"></textarea>
<label>Shift key (comma-separated, added at encipherment)</label><input type="text" id="dk">
<label>Homophonic key (H1 symbol 0,1,2,&hellip; &rarr; letter)</label><input type="text" id="dh">
<button onclick="decode()">Decode</button>
<pre id="dout"></pre>
</div><div>
<h3>Encoder (Duman-style)</h3>
<label>Plaintext</label><textarea id="ep" rows="5">It was the best of times, it was the worst of times, it was the age of wisdom, it was the age of foolishness, it was the epoch of belief, it was the epoch of incredulity, it was the season of Light, it was the season of Darkness</textarea>
<label>Homophones M (size of the H1 alphabet; at most 57, and the text should be several times longer than M)</label><input type="text" id="em" value="30">
<label>Shift key mod 57</label><input type="text" id="ek" value="10,49,51,29,26,25">
<button onclick="encode()">Encode</button> <button onclick="encodeChallenge()">Re-encode the challenge plaintext</button>
<pre id="eout"></pre>
</div></div>
<h3>Visualizer</h3>
<p>Show: <button onclick="show('c')">ciphertext</button><button onclick="show('h')">H1 (shift removed)</button><button onclick="show('p')">plaintext</button>
&nbsp;Colours mark the six columns (position mod 6). Hover over a cell to highlight every cell with the same H1 symbol, which is always the same letter.</p>
<div id="grid"></div>
<div id="info">Hover a cell.</div>

<h2>6. How it was found (chronology of this attack)</h2>
<ol>
<li>Recovered the thread from the local zodiackillerfacts-archive.org crawl and the Wayback Machine. I also read all of Duman&rsquo;s archived posts (topics 1379, 1426, 1450, 1470, 1472, 1483, 1492, 1493, 1502, 1537). None of them reveals the method.</li>
<li>Ran the solver on the raw ciphertext: junk (14,055). Bigram repeats looked random at every period, so a Z340-style transposition was not obvious.</li>
<li>Solved Duman&rsquo;s 10 Sep 2012 test cipher (3.1). It showed that his program produces rotating, alphabetically ordered homophones, and that gave a structural fingerprint to test for.</li>
<li>Ruled out a pure rearrangement of such output: per-symbol counts would have to form at most about 26 runs of near-equal values, and the challenge needs 43. Also ruled out simple chaining (running sums or differences of symbols) and progressive keys: none brings the fingerprint back.</li>
<li>The same-symbol coincidence test by period showed multiples of 6 (3.2). The column-window test confirmed it and gave the H1 size (44). Enumerating the shifts brought back the fingerprint (21 vs. &le;3). The solver then produced readable English, which was identified as Swift.</li>
<li>Rebuilt Duman&rsquo;s program exactly and re-enciphered the plaintext: identical to the posted ciphertext.</li>
</ol>

<h2>7. Files</h2>
<ul>
<li><code>work/cipher.txt</code>, <code>work/cipher.num</code>: ciphertext (as posted, and as numbers 0&ndash;56). <code>work/plaintext.txt</code>: the 340 plaintext letters.</li>
<li><code>work/test_cipher_2012-09-10.txt</code>: Duman&rsquo;s earlier test output. <code>results/test2012_solve.txt</code>: its solution and key.</li>
<li><code>work/attack.py</code>: keyless attack (period, shifts, fingerprint). <code>work/detect.py</code>: alternation fingerprint. <code>work/gen2.py</code>: exact re-implementation of Duman&rsquo;s generator, which checks both ciphers. <code>work/azsolve.c</code>: AZdecrypt-style homophonic solver (copied from the Hamel-Bruynincx report).</li>
<li><code>results/period_coincidence_z.txt</code>, <code>results/window_width_by_period.txt</code>, <code>results/attack_log.txt</code>, <code>results/planted_controls.txt</code>, <code>results/null_within_column_shuffle.txt</code>, <code>results/reproduce_exact.txt</code>: the evidence quoted above.</li>
<li><code>results/thread_*.txt</code>, <code>results/t1426_*.txt</code>: the parsed forum threads. <code>src/</code>: the archived HTML pages of topics 1472, 1426 (pages 1&ndash;3), 1470, 1493 and 1537.</li>
</ul>

<h2>8. Credits and sources</h2>
<ul>
<li><b>Duman / Daniels Umanovskis</b>: made and posted the challenge (zodiackillerfacts.com topic 1472, 25 Sep 2012), the 10 Sep 2012 test cipher that exposed his generator, and zkdecrypto-lite.</li>
<li><b>smithy</b>: the only other poster in the thread. <b>Michael Butterfield</b>: ran the zodiackillerfacts.com forum.</li>
<li><b>Dave Oranchak</b> (doranchak): kept the 2012 copy of the challenge, corresponded with Duman on the forum, wrote the 2012 zkdecrypto-lite article, and asked for this investigation.</li>
<li><b>Brax Sisco, Wesley Hopper, Michael Eaton</b> (ZKDecrypto). <b>glurk</b> (ZKDecrypto developer; probably Brax Sisco, see above).</li>
<li><b>Jarl Van Eycke</b> (AZdecrypt, whose solver design the C solver follows) and the AZdecrypt n-gram tables (&ldquo;beijinghouse&rdquo; 5-grams).</li>
<li><b>Jonathan Swift</b>, <i>Gulliver&rsquo;s Travels</i> (1726), text from <a href="https://www.gutenberg.org/ebooks/829">Project Gutenberg #829</a>.</li>
<li>Archives: <a href="https://web.archive.org/">Internet Archive Wayback Machine</a>; the 2015 zodiackillerfacts-archive.org crawl.</li>
<li>Code: <a href="https://github.com/jh125486/zkdecrypto-lite">zkdecrypto-lite (GitHub export)</a>, <a href="https://github.com/glurk/zkdecrypto">ZKDecrypto (GitHub export)</a>, <a href="https://github.com/umanovskis/lgp-decrypto">lgp-decrypto</a>.</li>
</ul>

<script>
const D={data_js};
const A0=65;
function num(s){{return [...s].filter(ch=>{{const c=ch.charCodeAt(0);return c>=65&&c<65+D.M;}}).map(ch=>ch.charCodeAt(0)-A0);}}
function parseKey(s){{return s.split(/[^0-9]+/).filter(x=>x.length).map(Number);}}
function decode(){{
  const c=num(document.getElementById('dc').value), k=parseKey(document.getElementById('dk').value), hk=document.getElementById('dh').value.trim();
  if(!k.length){{document.getElementById('dout').textContent='need a key';return;}}
  const h=c.map((v,i)=>((v-k[i%k.length])%D.M+D.M)%D.M);
  const p=h.map(x=>x<hk.length?hk[x]:'?').join('');
  const hs=h.map(x=>String.fromCharCode(A0+x)).join('');
  document.getElementById('dout').textContent='H1:    '+hs.replace(/(.{{48}})/g,'$1\\n       ')+'\\nplain: '+p.replace(/(.{{48}})/g,'$1\\n       ');
}}
function makeKey(pt,M){{
  const cnt={{}}; for(const ch of pt) cnt[ch]=(cnt[ch]||0)+1;
  const letters=Object.keys(cnt).sort(); const avg=Math.max(1,Math.floor(pt.length/M));
  const k={{}}; letters.forEach(l=>k[l]=Math.max(1,Math.floor(cnt[l]/avg)));
  let tot=letters.reduce((a,l)=>a+k[l],0);
  const rem=letters.filter(l=>cnt[l]>=avg).sort((a,b)=>(cnt[b]%avg)-(cnt[a]%avg)||cnt[b]-cnt[a]);
  let i=0; while(tot<M&&rem.length){{k[rem[i%rem.length]]++;tot++;i++;}}
  while(tot>M){{ /* short texts only (not needed for Duman's ciphers): trim the largest k */
    const l=letters.filter(x=>k[x]>1).sort((a,b)=>k[b]-k[a]||cnt[a]-cnt[b])[0]; if(!l) break; k[l]--; tot--; }}
  const start={{}}; let s=0; letters.forEach(l=>{{start[l]=s;s+=k[l];}});
  return {{k,start,total:s}};
}}
function encodeText(pt,M,key){{
  pt=pt.toLowerCase().replace(/[^a-z]/g,'');
  const {{k,start,total}}=makeKey(pt,M); const used={{}}; const out=[];
  for(const ch of pt){{const u=used[ch]||0; out.push(start[ch]+u%k[ch]); used[ch]=u+1;}}
  const c=out.map((v,i)=>String.fromCharCode(A0+(v+key[i%key.length])%D.M)).join('');
  let hk=''; Object.keys(start).sort().forEach(l=>{{hk+=l.repeat(k[l]);}});
  return {{c,hk,total}};
}}
function encode(){{
  const r=encodeText(document.getElementById('ep').value, parseInt(document.getElementById('em').value)||44, parseKey(document.getElementById('ek').value));
  document.getElementById('eout').textContent=r.c.replace(/(.{{17}})/g,'$1\\n')+'\\n\\nH1 key ('+r.total+' symbols):\\n'+r.hk.replace(/(.{{40}})/g,'$1\\n')+(r.total>D.M?'\\nwarning: more than 57 symbols':'');
}}
function encodeChallenge(){{
  const r=encodeText(D.plain,44,D.key);
  document.getElementById('eout').textContent=r.c.replace(/(.{{17}})/g,'$1\\n')+'\\n\\nidentical to the posted challenge: '+(r.c===D.cipher);
}}
const H=[...D.cipher].map((ch,i)=>((ch.charCodeAt(0)-A0-D.key[i%6])%D.M+D.M)%D.M);
let mode='c';
function show(m){{mode=m; const g=document.getElementById('grid'); g.innerHTML='';
  [...D.cipher].forEach((ch,i)=>{{const d=document.createElement('div'); d.className='c'+(i%6);
    d.textContent= m==='c'?ch : m==='h'?String.fromCharCode(A0+H[i]) : D.plain[i].toUpperCase();
    d.onmouseenter=()=>hover(i); g.appendChild(d);}});
}}
function hover(i){{
  const cells=document.getElementById('grid').children;
  for(let j=0;j<cells.length;j++){{cells[j].classList.toggle('same',H[j]===H[i]); cells[j].classList.toggle('sel',j===i);}}
  const n=H.filter(x=>x===H[i]).length;
  document.getElementById('info').textContent='pos '+i+' (row '+(Math.floor(i/17)+1)+', col '+(i%17+1)+'), column class '+(i%6)+': cipher '+D.cipher[i]+' ('+(D.cipher.charCodeAt(i)-A0)+') - shift '+D.key[i%6]+' = H1 '+String.fromCharCode(A0+H[i])+' ('+H[i]+') = '+D.plain[i].toUpperCase()+'   ['+n+' occurrences of this H1 symbol]';
}}
document.getElementById('dc').value=D.cipher.replace(/(.{{17}})/g,'$1\\n');
document.getElementById('dk').value=D.key.join(',');
document.getElementById('dh').value=D.h1key;
decode(); encode(); show('c');
</script>
</body></html>
'''
open('../index.html', 'w').write(page)
print('wrote', len(page), 'bytes; H1 key', H1KEYSTR)
