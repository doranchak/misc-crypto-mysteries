"""Report prose for build_report.py (writes results/report_text.json)."""
import json, os, html
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open(R + '/results/solution.json')); L = json.load(open(R + '/results/layers.json'))
pt = S['plaintext']; KEY = S['key']
c2l = S['code_to_letter']; codes = sorted(L['placeholder'])
T = {}
T['TITLE'] = 'Challenge: decode this text, 3 historic levels of encryption (r/ciphers 1yqidtb): solved, Bacon 10-bit + Tree-of-Life transposition + Vigenère'
T['H1'] = 'u/Historical_Put_2183’s “decode this text, I used 3 historic levels of encryption” (r/ciphers)'
T['SUBTITLE'] = 'Four layers peeled: case-Bacon with a private 10-bit alphabet, per-word columnar transposition keyed by the sephiroth, word reversal, and a 36-letter Vigenère on a keyed tabula. Report updated 2026-12-26.'
T['STATUSCLASS'] = ''
T['STATUS'] = f'''<div class="big">SOLVED. The hidden message is the OP's English note to solvers:</div>
<div class="pt" style="font-size:1.05rem">{html.escape(pt)}</div>
<p>(“area ready” is in the ciphertext as a 4-letter word, so it is the OP's own slip for “are ready”.)</p>
<ul>
<li><b>Layer 4, Bacon:</b> UPPERCASE = 1, lowercase = 0, in 10-letter groups. There are 28 codes: 26 letters, a null and a word separator.</li>
<li><b>Layer 3, transposition:</b> each word goes through a columnar transposition. The key changes every 10 words: KETER, BINAH, HOKMA, GEVURAH, HESED, TIFERET, NETZAH, HOD.</li>
<li><b>Layer 2:</b> the letters of each word are reversed.</li>
<li><b>Layer 1, Vigenère:</b> the key is 36 letters long. Combined with the unknown 10-bit letter table, this layer is a Quagmire II. It was broken without any key or crib by a new solver (section 6): exact key DP, three anchored codes and a beam search. As an equivalent key, the code table in section 7 with Vigenère key <code>{KEY}</code> on a standard tabula gives the plaintext exactly.</li>
<li><b>Still open, and the OP's own “next challenge”:</b> the two “symbolic phrases” he used for the tabula. The OP later explained the method: a tabula keyed by the first Latin phrase, then on each row “go forward” by the alphabet number of the matching letter of the second sentence. The 36 row shifts are fixed exactly by the ciphertext, but they are far too evenly spread to come from one Latin sentence: IC 0.030, and none of 186,108 Latin windows is that flat. So each shift must combine one letter from each phrase, as the OP's wording says. Searches over the Vulgate, Caesar, a Gutenberg Latin sample, 2,193 Latin phrases and dictionary-constrained two-text splits have not found the pair yet (section 12).</li>
</ul>
<p class="small">The message ends “ps dont share your findings”. This page shares them, as the collection does for every puzzle. The OP's comment in the thread had already named all four methods.</p>'''
T['BACONNOTE'] = 'After solving, each code also has an <b>equivalent letter</b>: its position on the Vigenère ring, with A = 0, so the page decodes with a standard tabula. The OP\'s own letter for each code cannot be recovered (section 12).'
T['BACONSTRUCT'] = '''<p class="small">Structure checks on the 26 letter codes, none of which led anywhere. No 5 or 6 bit positions identify a letter on their own, so the codes are not a 5-bit Bacon code with bits scattered or doubled. XOR, AND and OR over any pairing of the bits never separates more than 22 letters. A numeric sort under any of the 10! bit orders gives neither the solved alphabet nor a keyword-mixed alphabet: the longest alphabetical run is 7, which is chance level. The null code <code>0110100110</code> is the first 10 bits of the Thue–Morse sequence, which may be a deliberate choice. Read as numbers, the letter codes cluster at 53–314 and 643–1010. The table looks hand-made or random.</p>'''
T['L1TEXT'] = f'''<h3>How it was solved</h3>
<ol>
<li><b>Exact keys for a given alphabet.</b> Fix a guess for σ (the order of the 26 codes around the Vigenère ring). The best 36 key shifts can then be found exactly. The columns form a cycle, and adjacent letters in a word only couple neighbouring key positions. So a cyclic Viterbi dynamic program over 36 × 26 states finds the key that maximises a letter-bigram score with word boundaries. One evaluation takes about 15–20 µs.</li>
<li><b>Plain annealing over σ fails.</b> Simulated annealing over σ, with the DP inside, solved only the easiest synthetic test ciphers. These had the same size as the challenge: 326 letters, 73 words, period 36, random σ and key. It solved 0 of 128 runs on the harder ones. A landscape study showed why. With 10 of the 26 codes scrambled, a σ scores worse than the typical false optimum, because the 36 free key shifts over-fit any wrong alphabet.</li>
<li><b>Anchors are enough.</b> If the relative ring positions of just <b>3–4 codes</b> are pinned correctly, the rest falls into place. The three most frequent codes (h, k, l) have only 25 × 24 = 600 possible relative arrangements, so every one of them can be tried.</li>
<li><b>Beam search instead of annealing.</b> For each arrangement, the other 23 codes are placed one at a time. Each next code is the one most often adjacent, inside words, to codes already placed. Partial alphabets are scored by the same exact DP, with unknown letters marginalised. Each partial solution keeps the best 100 placements. The score is a word-length/position-conditioned letter model, P(letter | previous letter, word length, place in word), which is far sharper than plain bigrams. On six synthetic test ciphers (3 English, 2 Italian, 1 Latin) the true arrangement solved <b>6 of 6</b>, at about 0.5 s per arrangement.</li>
<li><b>The real cipher.</b> All 600 arrangements were run with English, Latin and Italian models. English arrangement 500 (h, k, l at ring offsets 0, 1, 22) scored <b>−686.9</b>. The next best English arrangement scored −1168.7. The best Latin and Italian scores were −1039.6 and −1251.4, both false-optimum level. The decryption reads as clean English throughout. Cross-check: holding this key fixed and fitting only the alphabet gives a 4-gram score of −787.7. 12,192 thematic key guesses scored no better than −1352: all 36-letter windows of the Latin carrier, sephiroth strings, Kabbalah and Latin mottos, and the post title.</li>
</ol>
<p>The method is new for this collection, and it is the key lesson. An unknown substitution on top of a periodic Vigenère with only about 9 letters per key position cannot be broken by annealing alone. Pinning a few codes and doing a beam search with the exact key DP breaks it in about two minutes.</p>'''
T['COLNOTE'] = 'The second header row is the equivalent key. Below each placeholder letter is the plaintext letter.'
# key tables
rows = ''.join(f'<tr><td class="mono">{c}</td><td class="num">{int(c,2)}</td><td class="mono">{L["placeholder"][c]}</td><td class="mono"><b>{c2l[c]}</b></td><td class="num">{L["codes"][c]}</td></tr>' for c in sorted(codes, key=lambda c: c2l[c]))
krow = ''.join(f'<td class="mono"><b>{ch}</b></td>' for ch in KEY)
kidx = ''.join(f'<td class="small">{i+1}</td>' for i in range(36))
colalpha = ''.join(f'<tr><td class="num">{i+1}</td><td class="mono">{KEY[i]}</td><td class="mono">{a}</td></tr>' for i, a in enumerate(S['column_alphabets']))
T['KEYTABLES'] = f'''<h3>Equivalent 10-bit alphabet (code → letter)</h3>
<p>The letter of each code is its position on the solved Vigenère ring. Shifting every letter and every key letter by the same amount gives the same decryption, so there are 25 other equally valid versions. All 26 codes occur. The null is <code>{L['null']}</code> and the separator is <code>{L['sep']}</code>.</p>
<div class="scroll"><table><tr><th>code</th><th class="num">value</th><th>placeholder</th><th>equivalent letter</th><th class="num">count</th></tr>{rows}</table></div>
<p class="mono small">letter → code: {' '.join(f"{v}={k}" for k, v in sorted(c2l.items(), key=lambda x: x[1]))}</p>
<h3>Equivalent Vigenère key (36 letters, standard tabula, C = P + K)</h3>
<div class="scroll"><table class="cols36"><tr class="hdr">{kidx}</tr><tr>{krow}</tr></table></div>
<p>The repetition pattern is fixed by the ciphertext. Any real key phrase must repeat its letters in exactly this way. The equivalent key has 20 distinct letters. A F Q E Q A <b>S S</b> M N O H V W T E C I B S X G Q M G F H K R N M X R B L K: positions 1 and 6 match, as do 3, 5 and 23; positions 7, 8 and 20; and so on. Positions 7–8 are a double letter.</p>
<details><summary>Per-position decryption alphabets (placeholder a–z → plaintext letter) for all 36 key positions</summary>
<div class="scroll"><table><tr><th class="num">pos</th><th>key</th><th>a b c d e f g h i j k l m n o p q r s t u v w x y z →</th></tr>{colalpha}</table></div></details>
<h3>Transposition keys</h3><p>See <a href="#transp">section 4</a>: KETER, BINAH, HOKMA, GEVURAH, HESED, TIFERET, NETZAH, HOD, one key per 10 words.</p>'''
T['VIZPT'] = ' and on to the plaintext'
T['ENCODEDEMO'] = 'hi redditor if you managed to decrypt this message you have all my esteem'
T['HOW'] = '''<ol>
<li><b>2026-12-22, first session (cloud).</b> Found the case-Bacon grouping: only 28 distinct codes, with a null and a separator. Recovered the sephiroth transposition keys, confirmed because the nulls fall at the end of every grid, and the word reversal. Found the 36-letter period. Then stopped: hill-climbing, beam search over word lists and a CP-SAT constraint model all failed on the Quagmire II layer, even on a synthetic test cipher. Its notes are in section 11.</li>
<li><b>2026-12-26, this session.</b> Rebuilt layers 4–2 from the post text and checked them (<code>work/pipeline.py</code>). The thread has no hints beyond the OP's method list. His other Reddit posts, found through the pullpush author search, show an Italian teenager interested in medieval and Roman history. Nothing in them related to the cipher. The word-length sequence did not match any text in the local English, Italian or Latin corpora. Word-length statistics favoured English slightly over Latin and Italian.</li>
<li>Built the exact key DP and benchmarked annealing on synthetic ciphers. Measured the basin of attraction (<code>basin.c</code>, <code>partial.c</code>), which led to the anchor idea. Three-anchor annealing (<code>anchsolve.c</code>) solved about 25% per arrangement. A first full pass on the real cipher found nothing.</li>
<li>Replaced annealing with a beam search (<code>beam.c</code>). Placement order follows adjacency, and the score uses the word-position letter model. It solved every synthetic test from the true arrangement. On the real cipher the full 600-arrangement English run gave the solution in under two minutes of wall time. The Latin and Italian runs gave nothing.</li>
<li>Checked the result: an independent end-to-end decryption from the capitalised Latin with the equivalent key (<code>work/solve_final.py</code>), the fixed-key alphabet fit, and the in-page decoder.</li>
<li>Looked for the tabula phrases. Tried every Caesar shift and affine transform of the key, keyword-mixed alphabets from about 450 theme words and Latin phrases, and the 36-letter repetition pattern against the corpora and phrase pairs. Also tried bit-ordered Bacon tables that would make the ring a keyword alphabet. All negative (section 12).</li>
<li><b>2026-12-26, revisit after the OP's tabula explanation.</b> Showed that no reading in which one phrase alone sets the shifts can fit: the shift sequence's letter-repeat statistics are impossible for Latin. Then searched for two phrases that combine into it: short-period splits, a letter n-gram beam over every phrase-1 length, a dictionary-constrained beam with a forced phrase-1 period, free two-text splits re-ranked by word bigrams, and corpus scans of the Vulgate, De Bello Gallico I–VII, a Gutenberg Latin sample and 2,193 phrases. Each method was first checked on synthetic keys built from known phrase pairs. All real-key results were negative (section 12; scripts in <code>work/phrases/</code>).</li>
</ol>'''
T['OPEN'] = '''<h3>The OP's explanation</h3>
<p>Asked how the tabula worked, the OP replied (quoted from the thread):</p>
<div class="pt" style="font-family:inherit">There are 2 latin sentences hidden in it<br><br>I used a system where you have a tabula with the first latin phrase as the key and on each row to find the letter you need to put in the codes text you go forward for the number of spaces equal to the number in the alphabet of the corresponding letter in the second latin sentence. Did I explain myself?</div>

<h3>What the ciphertext fixes</h3>
<ul>
<li>The 36 row shifts are fixed exactly, up to one constant added to all of them: <code>0 5 16 4 16 0 18 18 12 13 14 7 21 22 19 4 2 8 1 18 23 6 16 12 6 5 7 10 17 13 12 23 17 1 11 10</code> (the equivalent key <code>AFQEQASSMNOHVWTECIBSXGQMGFHKRNMXRBLK</code>). All 326 letters fit with no exception, and the code/key graph is connected, so no part of the key floats free.</li>
<li>The plaintext letters are placed by their plain A–Z order. A tabula where the plaintext letter is looked up inside the phrase-keyed alphabet (the usual hand method with a keyed tabula, “Quagmire III”) cannot produce this data. The OP's tabula therefore has a plain A–Z header, or its keyed alphabet is hidden inside the private 10-bit table, which absorbs any relabelling of the cipher letters.</li>
</ul>

<h3>One phrase alone cannot be the shift sequence</h3>
<ul>
<li>Several readings have the second sentence alone pick the rows: by its A–Z number, by its position in the phrase-keyed alphabet, or by a 23-, 24- or 25-letter Latin alphabet. The first session's “36-letter cryptogram” model is one of these. In all of them, the 36 shifts would be a letter-for-letter relabelling of a 36-letter Latin sentence and would keep its letter-repeat statistics.</li>
<li>They don't. The shifts take 20 different values and none occurs more than 3 times (IC 0.030). Of 186,108 36-letter windows of Latin text, <b>none</b> has an IC that low (mean 0.070, sd 0.013). Only 0.01% have no letter more than 3 times. This holds whatever the 10-bit table is.</li>
<li>So each shift must combine two letters, one from each phrase. That is also the most literal reading of the OP's words: the first phrase picks the row as an ordinary Vigenère key, then you count forward by the second phrase's letter number. In effect the 36-letter key is the second sentence Vigenère-enciphered with the first as key. The key's length, 36, is then the length of the second sentence, and the first phrase repeats along it.</li>
</ul>

<h3>Search for two phrases that combine into the shifts</h3>
<p>Each method was first run on synthetic keys built from known Latin pairs, and recovered them, before the real key was tried.</p>
<div class="scroll"><table>
<tr><th>Test</th><th>Synthetic check</th><th>Real key</th></tr>
<tr><td>Two short repeating phrases whose lengths give period 36 (4+9, 4+18, 9+12, 12+18)</td><td>exact algebraic test</td><td>inconsistent: 17–26 of 18–27 checks fail</td></tr>
<tr><td>Letter 4-gram beam: phrase 1 of each length 1–36 repeating over a 36-letter Latin phrase 2 (sum and both differences)</td><td>“carpe diem” + Genesis 1:1 recovered, score −94</td><td>best −128 to −193 for lengths ≤ 16, far below a real pair. Longer lengths reach only noise level.</td></tr>
<tr><td>Dictionary beam (98k Latin word forms): phrase 1 forced to repeat with period 4–35, word break at each repeat. Plain sum, and a keyed-tabula variant where phrase 1 adds its keyword-alphabet positions.</td><td>“in hoc signo vinces” + Genesis found, −77.6</td><td>no parse at all for periods ≤ 10. Best −136 to −195 for periods ≤ 26. Periods ≥ 27 give only word salad (about −120).</td></tr>
<tr><td>Free two-text split, both 36 letters, re-ranked by a Latin word-bigram model</td><td>Cato's “ceterum censeo…” + Genesis ranked first, −97</td><td>best −117, all word salad. No grammatical pair.</td></tr>
<tr><td>Corpus scans: every word-aligned 36-letter window, and every shorter phrase repeated, as either phrase. Sources: Clementine and modern Vulgate, De Bello Gallico I–VII, a 3 MB Gutenberg Latin sample, 2,193 Wikipedia/curated Latin phrases. Sum, difference, keyed-alphabet and first-occurrence variants.</td><td>Genesis + “carpe diem” found at −1.9 / −2.4 per letter</td><td>best remainder −3.3 per letter. Latin scores about −2.</td></tr>
<tr><td>Phrase-keyed alphabets from the 2,193 phrases, all offsets and directions</td><td>—</td><td>best −4.4 per letter</td></tr>
</table></div>

<h3>Where that leaves the phrases</h3>
<ul>
<li>If the method is as the OP describes, the second sentence has exactly 36 letters and the first is at least about 27 letters long. At least one of them uses words or spellings outside the corpora and vocabulary above, such as names, transliterated Hebrew from the Kabbalah theme, or unusual spellings. Or there is a step the OP did not mention.</li>
<li>Four answers from the OP would settle it:
  <ol>
  <li>Is the plaintext letter found in a plain A–Z top row, or in the phrase-keyed row?</li>
  <li>Is each row picked by a letter of the first phrase, with the count forward by the second phrase's letter starting from the plaintext column?</li>
  <li>How long are the two phrases? The shift pattern repeats every 36 letters.</li>
  <li>In what order were the 10-bit codes assigned to letters?</li>
  </ol></li>
</ul>

<h3>Other open questions</h3>
<ul>
<li><b>“The encryption steps and their meaning”</b>, the OP's other “next challenge”. The steps are established: Bacon, the Tree-of-Life transposition, reversal and Vigenère. The sephiroth are “the meaning” of the transposition keys. The meaning of the tabula phrases stays open.</li>
<li>The 10-bit letter table itself, if the OP followed a rule, is unknown (section 3). The codes show no complement, reversal or 5-bit sub-structure.</li>
</ul>'''
T['FILES'] = '''<ul>
<li><code>src/thread.html</code>: saved Reddit thread. <code>src/cover_text.txt</code>: the post body (the ciphertext).</li>
<li><code>results/thread.json</code>: post and comments as text. <code>results/layers.json</code>: every intermediate stage. <code>results/period_ic.json</code>: IC by period.</li>
<li><code>results/solution.json</code>, <code>results/plaintext.txt</code>: equivalent key, ring, per-column alphabets and plaintext. <code>results/beam_real_{en,la,it}_all.txt</code>: all 600 arrangements per language. <code>results/thematic_key_test.txt</code>. <code>results/cipher_progress.md</code>: first-session notes.</li>
<li><code>work/pipeline.py</code>: layers 4→2. <code>work/beam.c</code> + <code>work/qlib2.h</code> + <code>work/runbeam.sh</code>: the solver that broke layer 1 (<code>CONN=1 USEPOS=1 ./beam ct lm/en 100 3 a b</code>). <code>work/solve_final.py</code>: end-to-end decryption.</li>
<li><code>work/qsolve.c</code>, <code>anchsolve.c</code>, <code>anch2.c</code>, <code>basin.c</code>, <code>partial.c</code>, <code>landscape.c</code>: the annealing solvers and landscape studies. <code>work/make_synth.py</code>, <code>synth/</code>: synthetic test ciphers. <code>work/keyfit.c</code>, <code>gen_keys.py</code>, <code>kwsearch.py</code>, <code>keycrypt.c</code>, <code>isoscan.c</code>, <code>bitperm_kw.c</code>: key and phrase tests.</li>
<li><code>work/make_lm.py</code>, <code>make_poslm.py</code>: language models built from Project Gutenberg English/Italian/Latin text and Wikipedia samples. Only the small tables are kept in <code>work/lm/</code>; rebuild the 4-gram <code>.q4</code> tables for la/it with make_lm.py.</li>
<li><code>work/phrases/</code>: the 2026-12-26 phrase search. <code>sep.c</code> (letter n-gram split), <code>wsepp.c</code> (dictionary split, forced period, <code>FO=1</code> keyed variant), <code>winscan.c</code> / <code>foscan.c</code> (corpus window scans), <code>scan*.py</code>, <code>alph.py</code> (phrase-list and reduced-alphabet tests), <code>iso.c</code> (isomorph word search), <code>bigram.py</code> (re-ranking). The corpora came from scrollmapper/bible_databases (VulgClementine.txt, Vulgate.txt), thelatinlibrary.com (Caesar), Wikipedia “List of Latin phrases” and Wiktionary; build the LM and vocab with <code>mklm2.py</code>, <code>prep.py</code> and <code>vocab.py</code>. Summary numbers are in <code>results/phrase_search.json</code>.</li>
<li><code>work/build_report.py</code> + <code>report_template.html</code> + <code>report_text.py</code>: this page.</li>
</ul>'''
json.dump(T, open(R + '/results/report_text.json', 'w'), indent=1)
print('ok')
