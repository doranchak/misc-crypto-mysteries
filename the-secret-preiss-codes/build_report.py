#!/usr/bin/env python3
"""Build index.html for the report on the coded asides in Byron Preiss's "The Secret" (1982).

Inputs: work/base_css.html (house style), work/tools.js (visualizers + encoder/decoder),
work/other_codes.html (section on the book's other coded items), images/*.
Run:  python3 build_report.py
"""
import os, html
HERE = os.path.dirname(os.path.abspath(__file__))
rd = lambda p: open(os.path.join(HERE, p), encoding='utf-8').read()

css = rd('work/base_css.html').replace('</style>', '''
  .kr{display:flex;gap:4px;margin:4px 0}
  .key{width:40px;height:44px;border:1px solid var(--line);border-radius:6px;background:var(--card);position:relative;font-family:var(--mono)}
  .key .s{position:absolute;top:3px;left:6px;font-size:.95rem;font-weight:650}
  .key .u{position:absolute;bottom:3px;right:6px;font-size:.78rem;color:var(--muted)}
  .key.used{background:var(--accent-bg)}
  .key.cur{outline:3px solid var(--hl);outline-offset:-1px}
  .strip{font-family:var(--mono);font-size:1.15rem;letter-spacing:.12em;margin:6px 0 0}
  .strip span.hi{background:var(--hl);color:#fff;border-radius:3px}
  .strip.mut{color:var(--muted);font-size:1rem}
  #kbdinfo,#zipinfo{font-family:var(--mono);font-size:.85rem;min-height:1.6em;margin-top:6px}
  .cardsvg svg{width:100%;height:auto;max-width:900px}
  .cardbg{fill:#f4ecd2;stroke:#b9a66d}
  @media (prefers-color-scheme: dark){.cardbg{fill:#3a3526;stroke:#7d6f45}}
  .hole{fill:var(--fg)} .nocode{fill:var(--bad);opacity:.35}
  .rl{font:10px var(--mono);fill:var(--muted)} .dg{font:9px var(--mono);fill:var(--muted);opacity:.55}
  .ct{font:12px var(--mono);fill:var(--fg);font-weight:700}
  .kpwrap{display:flex;gap:22px;flex-wrap:wrap;align-items:flex-start}
  #keypad{display:grid;grid-template-columns:repeat(3,64px);gap:6px}
  .pk{height:60px;border:1px solid var(--line);border-radius:10px;position:relative;text-align:center;font-family:var(--mono);
      background:color-mix(in srgb,var(--series-1) calc(var(--a)*100%),var(--card))}
  .pk b{display:block;font-size:1.25rem;padding-top:6px}
  .pk small{display:block;font-size:.62rem;color:var(--fg);opacity:.8}
  .pk i{position:absolute;top:2px;right:5px;font-size:.62rem;font-style:normal}
  .pk.cur{outline:3px solid var(--hl);outline-offset:-1px}
  .pk.prev{outline:2px dashed var(--hl);outline-offset:-1px}
  #zipstrip{font-family:var(--mono);font-size:1.15rem;letter-spacing:.08em;word-break:break-all;max-width:560px}
  #zipstrip span.hi{background:var(--hl);color:#fff;border-radius:3px}
  #zipstrip span.brk{margin-left:.6em}
  .verdict{font-weight:650}
  .two{display:grid;grid-template-columns:1fr 1fr;gap:14px}
  @media (max-width:720px){.two{grid-template-columns:1fr}}
  .wheel{display:flex;flex-wrap:wrap;gap:5px;font-family:var(--mono);font-size:.82rem;margin:6px 0}
  .ww{border:1px solid var(--line);border-radius:5px;padding:2px 6px;background:var(--card);position:relative}
  .ww sup{color:var(--muted);font-size:.6rem;margin-right:3px}
  .ww.out{opacity:.35;text-decoration:line-through}
  .ww.pick{background:var(--accent-bg);border-color:var(--accent)}
  .ww.cur{outline:3px solid var(--hl);outline-offset:-1px}
  .ww b{position:absolute;top:-8px;right:-6px;background:var(--accent);color:#fff;border-radius:8px;font-size:.6rem;padding:0 4px}
  img.scan{max-width:100%;border:1px solid var(--line);border-radius:6px;display:block}
</style>''')

other = rd('work/other_codes.html')
tools_js = rd('work/tools.js')

H = []
w = H.append
w(f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Secret (Byron Preiss, 1982): the coded asides in the field guide</title>
{css}
</head>
<body>
<main>
<h1>The Secret (Byron Preiss, 1982): the Post Monster General’s zip code and the Glitch symbols</h1>
<div class="sub">Two “coded” passages from the treasure-hunt book <i>The Secret</i>, as posted by Klaus Schmeh (Cipherbrain, 1 Oct 2021), checked against the 1981 typescript, plus other coded items from the book and its side hunt · report 2026-12-07</div>
''')

w('''<div class="card status">
  <div class="label">Status</div>
  <div class="big">Explained, not ciphers. Both passages are jokes in the book’s humorous field guide to the “Fair People”. Neither hides a message, and the clearest evidence is a 1981 typescript of the entry, which has a <i>different</i> digit string.</div>
  <ul>
    <li><b>The 41-digit “zip code”</b> (entry <i>THE POST MONSTER GENERAL</i>, p.186) closes a send-up of “completely digital addressing”, written a year before the nine-digit ZIP+4 arrived (1983). In the typed 1981 draft the same line reads <code>565<b>666666</b>98674839485847<b>7</b>594737747474733</code> (39 digits). The printed book has <code>56<b>55555555</b>98674839485847<b>77</b>594737747474733</code> (41 digits). The long run changed from six 6s to eight 5s and a 7 was added; only the middle and the ending were kept. No one edits a ciphertext that way. On its own the string is also implausible as one: digits 3–9 only, a run of eight, and a 7-4-7-4 seesaw. Phone keypad, multi-tap, digit pairs, word lengths and ZIP-chunk readings all fail.</li>
    <li><b>The Glitch string</b> <code>@#$%¢&amp;*”?:¼)&amp;*%$#.</code> (entry <i>GLITCHES</i>, p.192) is a grawlix, the comic-strip stand-in for swearing. Every symbol is the shifted character of a key on an IBM Selectric typewriter: Shift-2 3 4 5 6 7 8, then four punctuation keys and Shift-0, then back down 7 8 5 4 3. The ¼ has no punch-card code, so the string cannot be a literal card. Read as a cryptogram it fits 2.15 million word pairs, and none finishes the sentence it sits in. Hunters on Quest4Treasure said the same in 2018 (catherwood, burnstyle).</li>
    <li><b>The drawn punch card</b> (a New York Telephone bill, signed by the illustrator John Pierard) has 26 holes at eight uneven heights. They do not sit on a real card’s 12-row grid and cannot be read as Hollerith code.</li>
    <li><b>Other items.</b> One coded note tied to the hunt is <b>solved and verified here</b>: Kit Palencar’s 2019 “13th casque” hint note (r/codes). Every 13th word, counting the signature and wrapping round, gives “Treasure be the overlooked puzzle is found to place some ground”. The phone numbers on the p.205 FOR SALE sign spell nothing, and the screen text in the p.191 painting cannot be read. The nine unfound casques of the main hunt are outside this report.</li>
  </ul>
  <p class="small">“Explained” is a judgement on the evidence below, not a proof that nothing is hidden. Hunters report that Preiss told the 2004 Cleveland finders the field guide holds no clues. That is second-hand, and this report does not depend on it.</p>
</div>
''')

w('''<h2 id="book">1. The book and the two passages</h2>
<div class="two">
<div>
<p><i>The Secret: A Treasure Hunt</i> (Bantam, 1982) by Byron Preiss pairs twelve paintings by John Jude Palencar with twelve verses. Each pair points to a small casque buried in a public place in North America, and each casque could be swapped for a jewel. Only three have been dug up: Chicago (1983), Cleveland (2004) and Boston (2019). Preiss died in 2005 without leaving the locations on record, so the other nine are still out there, and that is the “nine prize puzzles” in Schmeh's title.</p>
<p>Besides the paintings and verses, the book contains a long, tongue-in-cheek field guide to the “Fair People” who came to the New World. Its text is credited to Sean Kelly and Ted Mann, both National Lampoon editors at the time; the magazine itself called the book their “bit o’ whimsy” (March 1983). JoEllen Trilling sculpted the Fair People figures for the photographs. Each entry has a mock-Latin name (<i>De liber deletrix</i>, <i>Computrescence</i>, <i>Etoin Shurdlu</i> …), a Range, Habits and History, and <b>Spotter’s Tips</b>. F Michael Lewis, who posted the two excerpts below in the Facebook group <i>Cryptograms &amp; Classical Ciphers</i>, told Schmeh: “There are a great number of coded messages in the book.” Schmeh's 2021 article asked his readers for ideas. It drew three suggestions (ASCII, EBCDIC, the shift row of a keyboard) and no solution.</p>
<p>In 2024 a group of hunters put the <a href="https://archive.org/details/the-secret-hunters-edition">“Hunters Edition”</a> on archive.org. It combines a full scan of the book, the 1983 Japanese edition’s pages and typed manuscript pages of the field guide given to the sculptress, labelled “JoEllen’s notes circa. 1981”, with handwritten edits. The draft of the Post Monster General entry decides section 3.</p>
</div>
<figure><img class="scan" src="images/book-cover-schmeh.png" alt="Cover of The Secret by Byron Preiss" style="max-width:220px"><figcaption>Cover as shown by Schmeh (2021).</figcaption></figure>
</div>
''')

w('''<h2 id="transcription">2. Transcription</h2>
<div class="two">
<figure><img class="scan" src="images/post-monster-zip-code.png" alt="Book excerpt: General is passionate about zip codes ... followed by a 41-digit number"><figcaption>Passage A: end of the Habits paragraph of THE POST MONSTER GENERAL (<i>De liber deletrix</i>), p.186 (image as posted by Schmeh).</figcaption></figure>
<figure><img class="scan" src="images/glitches-punch-card.png" alt="Book page: GLITCHES, Computrescence, with a symbol string and a drawing of a punch-card telephone bill"><figcaption>Passage B: GLITCHES (<i>Computrescence</i>), p.192, the last page of an entry that starts on p.190. The facing p.191 is a full-page John Pierard painting.</figcaption></figure>
</div>
<div class="card">
<div class="label">Passage A, verbatim</div>
<pre class="tr">[…] The Post Monster
General is passionate about zip codes, and is working towards completely dig-
ital addressing. For example: Mr. 639 7644, 532 2nd Avenue, 67opolis, 51st
State, 1st Country, 3rd World
56555555559867483948584777594
737747474733 (etc.)</pre>
<p class="small">The Post Monster General is a postal gremlin. He speeds up the bulky offers from Publishers Clearing House, holds back perishable packages and personal mail, and sentences checks “to moulder indefinitely in a canvas bag”. The digit lines were counted glyph by glyph from pixel columns, on Schmeh’s image and on the archive.org scan: <b>29 + 12 = 41 digits</b>, with exactly eight 5s after the opening <code>56</code>. A Quest4Treasure transcription from 2018 has the same 41 digits. A quick read finds nine 5s, so check the count before using any copy.</p>
<div class="label" style="margin-top:12px">Passage B, verbatim</div>
<pre class="tr">GLITCHES
Computrescence
This very field guide, which was typeset by computer, nevertheless dares to
reveal the answer to the omnipresent Glitch threat. What we must all do,
right now, is @#$%¢
&amp;*”?:¼)&amp;*%$#.
☞ SPOTTER'S TIPS: For those of us not busy frying our minds over handy-dandy
home video games and portable data retrieval units, Glitches can most often be
sighted leering out the window of the envelope containing a utility bill for
seventy-five million dollars, past due.
[drawing: Glitches around a giant punched-card bill, “New York Telephone”, “Do not fo[ld …]”, signed Pierard]
Glitches' bytes are bigger than their barks. They love punch (cards).</pre>
<p class="small">Symbol string: <code>@ # $ % ¢</code> ⏎ <code>&amp; * ” ? : ¼ ) &amp; * % $ # .</code>. The fourth character of line 2 is a closing double quote (two raised commas, ’’). The line breaks after ¢ with no hyphen. In justified type that may or may not stand for a space, so both readings were tested below. That gives 17 symbols, then a full stop.</p>
</div>
<div class="two">
<figure><img class="scan" src="images/zip-digits.png" alt="Close-up of the two digit lines"><figcaption>The digit lines, unretouched crop.</figcaption></figure>
<figure><img class="scan" src="images/glitches-symbol-line.png" alt="Close-up of the symbol string"><figcaption>The symbol string, unretouched crop.</figcaption></figure>
</div>
''')

w('''<h2 id="zip">3. Passage A: the 41-digit “zip code”</h2>
<h3>What the string looks like</h3>
<table>
<tr><th>Digit</th><th class="num">3</th><th class="num">4</th><th class="num">5</th><th class="num">6</th><th class="num">7</th><th class="num">8</th><th class="num">9</th><th class="num">0, 1, 2</th></tr>
<tr><td>Count</td><td class="num">4</td><td class="num">7</td><td class="num">11</td><td class="num">2</td><td class="num">10</td><td class="num">4</td><td class="num">3</td><td class="num">0</td></tr>
</table>
<ul>
<li><b>Only seven different digits (3–9).</b> If the digits were drawn uniformly from 0–9, the chance of never seeing a 0, 1 or 2 in 41 draws is 0.7<sup>41</sup> ≈ 4.5 × 10<sup>−7</sup>. The string was built from a restricted set on purpose.</li>
<li><b>A run of eight 5s</b> (positions 3–10). Even drawing from just those seven digits at random, a run of 8 turns up in about 1 string in 40,000 (simulation, 200,000 trials).</li>
<li><b>Patterned endings:</b> <code>777</code>, then <code>7 3 77 4 7 4 7 4 7 33</code>, a seesaw between 7 and 4 that ends on a doubled 3. Runs: <code>5 6 5×8 9 8 6 7 4 8 3 9 4 8 5 8 4 7×3 5 9 4 7 3 7×2 4 7 4 7 4 7 3×2</code>.</li>
<li>The address before it is also all numbers: a person (<code>Mr. 639 7644</code>, shaped like a 7-digit phone number), a street (<code>532 2nd Avenue</code>), a city (<code>67opolis</code>), then <code>51st State, 1st Country, 3rd World</code>. The long number is the ZIP code that “completely digital addressing” needs, followed by “(etc.)”.</li>
</ul>
<h3>The 1981 typescript: the digits were changed before printing</h3>
<div class="two">
<figure><img class="scan" src="images/draft-1981-header.png" alt="Typed heading THE POST MONSTER GENERAL with handwritten De liber deletrix"><img class="scan" src="images/draft-1981-address.png" alt="Typed address lines ending in the digit string 565666666986748394858477594737747474733 (etc)" style="margin-top:6px"><figcaption>The typed draft (“JoEllens notes circa. 1981, page 1 of 2”, archive.org Hunters Edition, leaf n413). Handwritten corrections: “3'rd” over “1'st”, and an overtyped 6 in 639.</figcaption></figure>
<div>
<p>The draft has the same joke address, laid out one line each, and a <b>different</b> number, counted glyph by glyph:</p>
<pre class="tr">draft 1981  565 666666   9867483948584 77  594 737747474733  (39 digits)
print 1982  56  55555555 9867483948584 777 594 737747474733  (41 digits)</pre>
<p>The middle 13 digits and the last 15 match. The opening run changed from six 6s to eight 5s, and <code>77</code> became <code>777</code>. That is how a typesetter or editor copies a filler string whose exact digits do not matter. A ciphertext, or a number a solver must use, would be copied exactly, and the author would have caught the change in proof. The draft also shows how the digits were typed: long runs of one key, then the next-door keys 7 and 4 hit in turn.</p>
</div>
</div>
<h3>Readings tried on the printed string anyway</h3>
<div class="tblwrap"><table>
<tr><th>Hypothesis</th><th>Test</th><th>Result</th></tr>
<tr><td>Phone-keypad spelling (one digit per letter, 1982 Bell dial: 2 ABC … 9 WXY)</td><td>Dictionary lookup of every segment, 235k-word list</td><td><span class="bad">Fails.</span> Eight 5s in a row would need eight letters all from J, K, L, and no English word has that. <code>6397644</code> gives only “new snig”/“news nig”; <code>532</code> = lea/kea; <code>67</code> = or/mr.</td></tr>
<tr><td>Multi-tap (press a key n times for its n-th letter)</td><td>Split into runs</td><td><span class="bad">Fails.</span> The run of eight 5s has no letter, and the single presses would spell consonant clumps.</td></tr>
<tr><td>Digit pairs: A1Z26, Polybius square, keypad (key, position)</td><td>Both pair alignments: <code>56 55 55 55 55 98 67 …</code> and <code>65 55 55 55 59 86 74 …</code></td><td><span class="bad">Fails.</span> Every pair is above 26, and second digits up to 9 exceed the 3 letters per key. As a 7×7 square (digits 3–9), 20 pairs with “55” four times in a row cannot be English.</td></tr>
<tr><td>Word lengths of a hidden sentence (Pilish style)</td><td>Share of 1–2-letter words in running English ≈ 17.5% (web word counts)</td><td><span class="bad">Implausible.</span> 41 words with none of length 1–2 has P ≈ 4 × 10<sup>−4</sup>.</td></tr>
<tr><td>Real ZIP codes (5- or 9-digit chunks)</td><td><code>56555 55555 98674 83948 58477 75947 37747 47473 3</code></td><td><span class="bad">No</span> pattern. Four of the eight full chunks are real ZIPs (55555 Young America, MN, the mail-in rebate address; 98674 Woodland, WA; 58477 Regan, ND; 75947 Geneva, TX), and four are not. That is about what chance gives, and none is near a found casque site. 41 is not a multiple of 5 or 9.</td></tr>
<tr><td>Phone-number style name “Mr. 639 7644”</td><td>Keypad words for 3+4 and 7 digits</td><td><span class="bad">No</span> word or name. It reads as a gag phone number.</td></tr>
</table></div>
<p class="verdict">Verdict: a joke on ever-longer ZIP codes, not a cipher. The Postal Service was then preparing ZIP+4 (introduced 1983; a GAO report to Congress that year dates its start to 1 Oct 1983). The Post Monster General takes it to the absurd: a 41-digit code, “(etc.)”, whose digits were changed between draft and print.</p>
''')

w('''<h3 id="kpviz">Visualizer: the string on a 1982 phone keypad</h3>
<p class="small">Step through the 41 digits. Each key is shaded by how often it occurs; the current digit is solid and the previous one dashed. The heavy use of 5, 7 and 4 and the 7↔4 seesaw at the end show up at once.</p>
<div class="kpwrap">
  <div id="keypad"></div>
  <div style="flex:1;min-width:260px">
    <div id="zipstrip"></div>
    <div class="row"><button class="btn" id="zprev">◀ Step</button><button class="btn" id="zplay">Play</button><button class="btn" id="znext">Step ▶</button></div>
    <div id="zipinfo"></div>
  </div>
</div>
''')

w('''<h2 id="glitch">4. Passage B: the Glitch string and the punch card</h2>
<h3>Every symbol is a shifted typewriter key</h3>
<p>On the IBM Selectric typewriters of the time, the shifted number row is <code>! @ # $ % ¢ &amp; * ( )</code>; the cent sign is on Shift-6, where modern keyboards have ^. The ½/¼ key sits right of P, <code>;:</code> and <code>'”</code> right of L, and <code>/?</code> at the end of the bottom row. <b>Every one of the 17 symbols is the shifted character of its key.</b> Shift-2 through 6 gives the first word, <code>@#$%¢</code>. The second word starts with Shift-7, 8, then hits four punctuation keys and Shift-0, and runs back down the number row: Shift-7, 8, 5, 4, 3. With Shift released, the string reads <code>23456 78'/;½078543</code>. On Quest4Treasure in March 2018, catherwood noted that “the symbols start out as simply the shifted chars on the numbers row”. burnstyle answered that “it’s literally shift+23456787654 with a couple ?,.’s thrown in” and that the character ratio “does not look like any sort of cipher”. Commenter QWER on Schmeh’s blog saw it again in 2021. The field guide even has a creature for this: TYPOGRAPHICAL TERRORS (<i>Etoin Shurdlu</i>, p.189) “insert … unknown symbols into codebooks”.</p>
<div id="kbd" style="margin:10px 0"></div>
<div id="kbdstrip"></div>
<div class="row"><button class="btn" id="kprev">◀ Previous symbol</button><button class="btn" id="knext">Next symbol ▶</button></div>
<div id="kbdinfo"></div>
<p class="small">Green keys are the ones the string uses; the large character is the shifted one, the small character the unshifted one.</p>

<h3>As a punch card</h3>
<p>The caption “They love punch (cards)” and commenter Manatag's EBCDIC idea invite a card reading. On an IBM 029 keypunch, the EBCDIC card code that has the ¢ sign, the string punches as below. Two things argue against a hidden card message. <b>¼ has no card code</b>, so the string could not have come from a card. And no consistent rule turns the punches into letters: dropping the 8-punch, for instance, gives <code>4 3 L U B · &amp; M 7 X 2 ? N &amp; M U L 3</code>.</p>
<div class="cardsvg" id="card"></div>
<div class="small" id="cardinfo"></div>
<div class="tblwrap"><table class="compact" style="margin-top:8px">
<tr><th>Symbol</th><td>@</td><td>#</td><td>$</td><td>%</td><td>¢</td><td>&amp;</td><td>*</td><td>”</td><td>?</td><td>:</td><td>¼</td><td>)</td><td>.</td></tr>
<tr><th>Selectric</th><td>⇧2</td><td>⇧3</td><td>⇧4</td><td>⇧5</td><td>⇧6</td><td>⇧7</td><td>⇧8</td><td>⇧'</td><td>⇧/</td><td>⇧;</td><td>⇧½</td><td>⇧0</td><td>.</td></tr>
<tr><th>IBM 029 punches</th><td>8-4</td><td>8-3</td><td>11-8-3</td><td>0-8-4</td><td>12-8-2</td><td>12</td><td>11-8-4</td><td>8-7</td><td>0-8-7</td><td>8-2</td><td class="bad">none</td><td>11-8-5</td><td>12-8-3</td></tr>
<tr><th>EBCDIC hex</th><td>7C</td><td>7B</td><td>5B</td><td>6C</td><td>4A</td><td>50</td><td>5C</td><td>7F</td><td>6F</td><td>7A</td><td>B7 (cp037)</td><td>5D</td><td>4B</td></tr>
<tr><th>ASCII decimal</th><td>64</td><td>35</td><td>36</td><td>37</td><td>— (162 Latin-1)</td><td>38</td><td>42</td><td>34</td><td>63</td><td>58</td><td>— (188 Latin-1)</td><td>41</td><td>46</td></tr>
</table></div>
<p class="small">The ASCII codes are 34–64 (punctuation). Turning the ASCII or EBCDIC values, or their decimal digit pairs, into letters (mod 26 under all 26 shifts, or as A1Z26 under every offset that keeps them in range: 104 candidates) gives nothing. The best candidate has only 56% of its letters inside dictionary words of three or more letters. Random letters with English frequencies, best of 104, reach 82% (median of 200 trials), so these mappings do worse than chance (<code>work/code_values_test.py</code>). The letter string Lewis passed on to Schmeh (“CFJB LEFT QOT IF JEDC”) also has 17 letters. Line them up one letter per symbol, though, and # becomes F at the start but C at the end, while &amp; becomes both E and F. So it is not a consistent decoding.</p>

<h3>As a substitution cryptogram</h3>
<p>The symbols do repeat, and that would fit a cryptogram. Write them as letters: <code>@#$%¢ &amp;*”?:¼)&amp;*%$#</code> = <code>PJIHQ ABCDEFGABHIJ</code>. The second word repeats its first two symbols and ends with the first word's middle three, reversed. A search over the 30,000 commonest English words, with a word break after ¢, at most two words per group and each symbol one letter, found <b>2,151,433 combinations that fit</b> (158,490 if ” is counted as two apostrophes). Without the break after ¢ the string is even less constrained. The best-scoring ones are unrelated word salad, and none completes “What we must all do, right now, is …”. Seventeen letters with this little repetition pin nothing down. The reversal is what a typist makes when running a finger back along the number row.</p>
<div class="card">
<div class="label">Try your own answer</div>
<p class="small">Type a 17-letter guess (5 + 12 letters, spaces ignored). The tester reports whether it fits the symbol pattern, with each symbol standing for one letter throughout.</p>
<div class="row"><input type="text" id="pguess" size="34" placeholder="e.g. PANIC + 12 letters"><button class="btn" id="pbtn">Test</button></div>
<div id="pout" class="small"></div>
</div>

<h3>The holes in the drawing</h3>
<figure><img class="scan" src="images/holes-overlay.png" alt="The punch-card drawing with all 26 drawn holes circled"><figcaption>All 26 drawn holes, circled: 23 on the card body (blue) and 3 on the stub above the tear line (orange).</figcaption></figure>
<p>A real 80-column card has 12 evenly spaced rows of holes. Here the hole centres sit at eight heights: the stub at y ≈ 577 px, then seven body levels at y ≈ 635, 680, 707, 718, 750, 813 and 833. The gaps between body levels are 45, 27, 11, 32, 63 and 20 px, which no 12-row grid allows. Within a cluster the spacing wanders from 9 to 17 px. At most one or two holes line up vertically, so almost every column would be a lone punch, which is a digit, never a letter (letters need a zone punch plus a digit punch). Clusters of 1–5 holes scattered across a bill is how an illustrator draws the idea of a punched card. The 26 holes match the alphabet only by count; they come in no order that could carry a message. The faint signature under the drawing matches the “PIERARD” on the facing painting. In August 2021, r/12keys user NVAGUp argued that p.192 turned upside down is a map of Manhattan, with the pencil as the Empire State Building. CapMcCloud asked whether anyone had decoded the holes as data, and NVAGUp said no one had. The geometry above is why there is nothing there to decode.</p>
<p class="verdict">Verdict: a grawlix. The “answer” is the Glitch, corrupting the text of a guide that was “typeset by computer”. The card is an illustration of a 1970s–80s punched-card phone bill (“Do not fold, spindle or mutilate”), and its holes are decoration.</p>
''')

w(other)

w('''<h2 id="tools">6. Encoder / decoder</h2>
<div class="card">
<div class="row">
<select id="tmode">
<option value="unshift">Selectric: shifted → unshifted</option>
<option value="shift">Selectric: unshifted → shifted (make a grawlix)</option>
<option value="holl">IBM 029: text → punch-card code</option>
<option value="l2d">Phone keypad: letters → digits</option>
<option value="d2l">Phone keypad: digits → letter choices</option>
<option value="runs">Digits → run lengths</option>
<option value="zip5">Digits → 5-digit ZIP chunks</option>
</select>
<button class="btn" id="tgo">Run</button>
</div>
<textarea id="tin">@#$%¢ &amp;*”?:¼)&amp;*%$#.</textarea>
<pre class="out" id="tout"></pre>
<div id="tcardwrap" style="display:none"><div class="cardsvg" id="tcard"></div><div class="small" id="tcardinfo"></div></div>
<p class="small">Try the digit modes on <code>56555555559867483948584777594737747474733</code>.</p>
</div>
''')

w('''<h2 id="open">7. Still open</h2>
<ul>
<li>A 1981 manuscript page for GLITCHES. The Hunters Edition holds manuscript pages for many entries but not this one. A typed grawlix in it, or a different one, would close the question as firmly as the zip-code draft does.</li>
<li>The painted screen text on p.191 and the “L A E N” letters some hunters see in the HIGH INTEREST WRAITH art (pp.206–207). Neither is readable at the available scan resolution, and the second was not checked here.</li>
<li>The nine unfound casques of the main hunt (verses and paintings) are outside this report.</li>
</ul>
''')

w('''<h2 id="files">8. Files and reproduction</h2>
<ul>
<li><code>images/</code>: the two page images as posted by Schmeh, crops, and the hole overlay (<code>work/make_figs.py</code>, hole centres in <code>work/holes.json</code>).</li>
<li><code>work/digits_tests.py</code>: digit counts, run test (Monte Carlo), pair and chunk splits, word-length check.</li>
<li><code>work/t9.py</code>: phone-keypad dictionary lookups (uses <code>/usr/share/dict/words</code>).</li>
<li><code>work/grawlix_crypto.py</code>: cryptogram parse search (<code>python3 work/grawlix_crypto.py 30000 A 2</code>; word counts in <code>work/words60k.txt</code>).</li>
<li><code>work/code_values_test.py</code>: ASCII/EBCDIC/digit-pair value mappings vs a chance baseline.</li>
<li><code>work/palencar_13th_note.py</code>: checks the every-13th-word answer to the 2019 hint note.</li>
<li><code>work/tools.js</code>: the visualizers and encoder/decoder on this page; <code>build_report.py</code> builds this page.</li>
</ul>
''')

w('''<h2 id="sources">9. Sources and credits</h2>
<ul>
<li>Klaus Schmeh, “Noch immer ungelöst: Neun Preisrätsel aus dem Jahr 1982”, Klausis Krypto Kolumne, 1 Oct 2021: <a href="https://scienceblogs.de/klausis-krypto-kolumne/2021/10/01/noch-immer-ungeloest-neun-preisraetsel-aus-dem-jahr-1982">scienceblogs.de</a> (English: <a href="https://scienceblogs.de/klausis-krypto-kolumne/still-unsolved-nine-prize-puzzles-from-1982/">still-unsolved-nine-prize-puzzles-from-1982</a>). The page images come from there. Excerpts first posted by F Michael Lewis in the Facebook group <i>Cryptograms &amp; Classical Ciphers</i>. Reader comments by Karo, EDW, Manatag and QWER.</li>
<li>Byron Preiss, <i>The Secret: A Treasure Hunt</i>, Bantam Books, 1982; paintings by John Jude Palencar. Background: <a href="https://en.wikipedia.org/wiki/The_Secret_(treasure_hunt)">Wikipedia</a>.</li>
<li>ZIP+4: <a href="https://facts.usps.com/decoding-the-zip-code/">USPS Postal Facts</a>; <a href="https://www.britannica.com/topic/ZIP-Code">Britannica</a>; GAO report GGD-83-84 (1983), <a href="https://www.gao.gov/assets/ggd-83-84.pdf">gao.gov</a>.</li>
<li>IBM 029 card code and EBCDIC: <a href="https://en.wikipedia.org/wiki/EBCDIC">Wikipedia: EBCDIC</a>, <a href="https://en.wikipedia.org/wiki/Punched_card#IBM_80-column_format_and_character_codes">Wikipedia: punched card codes</a>.</li>
<li>OTHER_SOURCES</li>
</ul>
</main>
<script>
''' + tools_js + '''
</script>
</body>
</html>
''')

out = ''.join(H)
extra = rd('work/other_sources.html') if os.path.exists(os.path.join(HERE, 'work/other_sources.html')) else ''
out = out.replace('<li>OTHER_SOURCES</li>', extra)
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(out)
print('wrote index.html', len(out))
