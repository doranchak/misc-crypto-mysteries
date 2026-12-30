# Build ../index.html (single-file report) from trans_v1.txt, strips_meta.json and the result notes below.
import json, os, collections, math, html

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

SAFE = {'|/': 'bar_slash', '|\\': 'bar_bslash', '\\|': 'bslash_bar', '/|': 'slash_bar', '|': 'bar', '/': 'slash',
        '\\': 'bslash', '<': 'lt', '>': 'gt', '[': 'box', '(': 'lparen', ')': 'rparen', '|_': 'barbot', 'O': 'Oslash',
        'X': 'X', 'Y': 'Y', 'c': 'c', 'J': 'J', 'L': 'L', 'r': 'r', 'k': 'k', 'g': 'g'}
DESC = {
    'r': 'below only: short stroke down-left from the stem, then straight down (like a hooked Γ)',
    ')': 'crossing: one smooth curve, top above the stem, bottom sweeping down-left; usually bold or retraced',
    '|/': 'crossing: straight vertical above the stem, straight diagonal down-left below (angled, thin)',
    'g': 'crossing: V-shaped loop above the stem, stem-line below that turns right (stick-figure shape)',
    '|': 'crossing: plain vertical bar through the stem',
    'c': 'above only: hook up from the stem, then to the right (┌)',
    '[': 'crossing: box open to the right, the stem as its middle bar (looks like E)',
    '<': 'crossing: chevron pointing back along the line (arms up-right and down-right)',
    'J': 'below only: down from the stem, then hooking left (┘ / ɟ)',
    'k': 'above only: vertical with a short diagonal (half of a k)',
    '/': 'crossing: long straight slash',
    '>': 'crossing: chevron pointing forward (arms up-left and down-left)',
    'X': 'crossing: two strokes crossing on the stem',
    '|\\': 'crossing: vertical above, diagonal down-right below',
    'Y': 'crossing: V above, vertical below; 11 of 12 are followed by [',
    'L': 'below only: down from the stem, then right (└)',
    '(': 'crossing: curved backslash (top up-left, bottom down-right)',
    '\\|': 'crossing: diagonal up-left above, vertical below',
    'O': 'crossing: long backslash with a small ring on the stem (Ø); always after r',
    '\\': 'crossing: long straight backslash',
    '/|': 'crossing: diagonal up-right above, vertical below (1 instance)',
    '|_': 'below only: short vertical (1 instance)',
}
# English solver's best key for the 22-class transcription (c1): not a solution, a starting point.
BEST_EN = {'c': 'i', 'J': 'n', ')': 'e', '>': 'r', 'L': 't', '|': 'o', '<': 'l', 'g': 't', 'r': 'a', '\\': 'c', '|/': 's',
           'k': 'n', 'X': 'd', '(': 'f', '/': 'r', '[': 'e', '|\\': 'g', 'O': 'b', '/|': 'p', '\\|': 'm', 'Y': 'h', '|_': 'y'}

lines = []
for ln in open(os.path.join(HERE, 'trans_v1.txt')):
    p = ln.split()
    if len(p) < 3:
        continue
    gl = []
    for q in p[2:]:
        a, x = q.rsplit('@', 1)
        gl.append([a, int(x)])
    lines.append({'id': '%s_%s' % (p[0], p[1]), 'page': int(p[0][1]), 'line': int(p[1]), 'glyphs': gl})
meta = json.load(open(os.path.join(HERE, 'strips_meta.json')))
for L in lines:
    m = meta[L['id']]
    L.update({'img': m['file'], 'x0': m['x0'], 'w': m['w'], 'h': m['h']})

# transcription JSON for download
json.dump({'source': 'https://www.reddit.com/r/Decoders/comments/1mtwd0u/',
           'orientation': 'photo turned 90 deg counter-clockwise: stems run left to right; page photo columns right-to-left = lines top-to-bottom',
           'x_units': 'pixels along the straightened stem strip of each line (strips.py)',
           'marks': {'.': 'solid dot (period?) at a line end', 'o': 'hollow circle at a line end'},
           'lines': [{'page': L['page'], 'line': L['line'], 'glyphs': [{'g': a, 'x': x} for a, x in L['glyphs']]} for L in lines]},
          open(os.path.join(HERE, 'transcription.json'), 'w'), indent=1)

seq = [[a for a, x in L['glyphs'] if a not in ('.', 'o')] for L in lines]
flat = [a for t in seq for a in t]
cnt = collections.Counter(flat)
N = len(flat)
ic = sum(v * (v - 1) for v in cnt.values()) / (N * (N - 1))
bg = collections.Counter(); tg = collections.Counter()
for t in seq:
    bg.update(zip(t, t[1:])); tg.update(zip(t, t[1:], t[2:]))

classes = [{'g': a, 'n': n, 'safe': SAFE[a], 'desc': DESC[a]} for a, n in cnt.most_common()]

RESULTS = [
    # (model, tokens/symbols, best score, null, verdict, note)
    ('Planted English control (same line lengths, 21 symbols)', '647 / 21', '17,314', '-', 'solved 99.2%', 'solver and 5-gram table work on this length'),
    ('Planted English + 7.6% look-alike misreadings', '686 / 22', '15,054', '-', 'readable', '"gonemadfromthecontagionofhamletsmadness..." with a few wrong letters'),
    ('Planted English + 17.8% look-alike misreadings', '686 / 22', '13,765', '-', 'readable', 'so ordinary transcription noise cannot explain a failure'),
    ('English, glyph = letter (22 classes)', '686 / 22', '12,511', '10,399-10,745', 'gibberish', 'stable over restarts; best fragment "listnotdefferent"'),
    ('English with word spaces (27-letter table)', '686 / 22', '16,286', '-', 'gibberish', 'scores on another scale; no readable words'),
    ('Every line reversed', '686 / 22', '12,269', '-', 'gibberish', 'forward stays best'),
    ('Boustrophedon (odd or even lines reversed)', '686 / 22', '12,061 / 12,317', '-', 'gibberish', ''),
    ('Reversed inside blocks of 2, 3 or 4 glyphs (all phases)', '686 / 22', '11,082-11,800', '-', 'gibberish', 'all below plain forward reading'),
    ('Merge Y+[ and r+O into one glyph each', '669 / 23', '12,696', '10,626', 'gibberish', 'pairs that never occur apart'),
    ('... and J+), |\\+), (+(, k+r, r+k', '620-653 / 24-28', '12,702-12,787', '10,739-11,045', 'gibberish', 'gap to null does not grow'),
    ('Split c into sharp and rounded', '686 / 23', '12,760', '-', 'gibberish', ''),
    ('Automatic k-means split of every class with 25+ instances', '686 / 35 and 48', '12,864-13,198', '11,460-12,053', 'gibberish', 'extra symbols only add solver freedom'),
    ('One-sided marks (r c J k L |_) as diacritics on the previous glyph', '~480 / 85', '14,415', '13,198-13,437', 'gibberish', 'fragments ("butisnt", "someofyou") are overfitting'),
    ('Same, attached to the next glyph', '~480 / 85', '14,424', '-', 'gibberish', ''),
    ('Diacritic read before / after its main glyph', '686 / 22', '11,267 / 11,751', '-', 'gibberish', ''),
    ('Top half and bottom half of each glyph as separate letters', '1,163 / 20', '14,186 (English), 20,650 (romaji)', '-', 'babble', 'IC 0.065 but no readable text'),
    ('Crib: "| J )" = THE', '686 / 22', '11,830', '-', 'rejected', 'worse than unconstrained'),
    ('Crib: "...a?e garden and"', '686 / 22', '12,147', '-', 'rejected', ''),
    ('Wortschatz 5-grams: Danish, Dutch, English, Finnish, French, German, Italian, Portuguese, Spanish, Swedish', '686 / 22', 'per-language scales', '-', 'all gibberish', 'Italian came closest in look, still no words'),
    ('Phonetic English (CMUdict respelling, coarse vowels, own table)', '686 / 22', '6,430 (own-table orthographic: 6,642)', '-', 'gibberish', 'table built from 30 Gutenberg books'),
    ('Japanese romaji (Aozora Bunko via pykakasi, own table)', '686 / 22', '11,731', '-', 'gibberish', 'romaji control solved 100%; letter profile was a close match, the text is not'),
    ('One glyph or glyph pair as word space', '-', '-', '-', 'no fit', 'every choice gives empty words or 16-29-letter words'),
]


def esc(s):
    return html.escape(str(s))


css = open(os.path.join(HERE, 'report.css')).read()

cls_rows = ''.join(
    '<tr><td><img class="g" src="img/glyphs/%s.jpg" alt=""></td><td class="tok mono">%s</td><td class="num">%d</td><td class="num">%.1f%%</td><td>%s</td><td><a href="img/catalog/%s.jpg">all %d</a></td></tr>'
    % (c['safe'], esc(c['g']), c['n'], 100 * c['n'] / N, esc(c['desc']), c['safe'] if c['g'] not in ('c', 'J', 'L', 'r', 'k', 'g') else 'g_' + c['g'], c['n'])
    for c in classes)

trans_rows = ''.join(
    '<tr><td class="mono">p%d L%d</td><td class="num">%d</td><td class="mono seqcell">%s</td></tr>'
    % (L['page'], L['line'], len([1 for a, x in L['glyphs'] if a not in '.o' or len(a) > 1]),
       esc(' '.join(a if a not in ('.', 'o') else ('●' if a == '.' else '○') for a, x in L['glyphs'])))
    for L in lines)

res_rows = ''.join('<tr><td>%s</td><td class="num">%s</td><td class="num">%s</td><td class="num">%s</td><td>%s</td><td class="small">%s</td></tr>'
                   % tuple(esc(v) for v in r) for r in RESULTS)

bigr = ', '.join('<code>%s %s</code> %d' % (esc(a), esc(b), v) for (a, b), v in bg.most_common(16))
trig = ', '.join('<code>%s</code> %d' % (esc(' '.join(k)), v) for k, v in tg.most_common(12))

DATA = {'lines': lines, 'classes': classes, 'best': BEST_EN}

page = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Phyrexian-inspired stem alphabet (r/Decoders 1mtwd0u): unsolved</title>
<style>
''' + css + '''
</style>
</head>
<body>
<main>
<h1>Phyrexian-inspired stem alphabet</h1>
<p class="sub">r/Decoders post 1mtwd0u by u/Patchwork1999, 18 August 2025: “Got bored, made an alphabet, curious on how long it will take people to crack it”. Attempted 29 December 2026.</p>

<div class="card status">
<div class="label">Status: unsolved</div>
<p>The two pages hold 686 glyphs of 22 kinds, on 26 lines. The reading order is settled: columns top to bottom, right to left. The glyph classes are drawn consistently. The glyph stream behaves like written language: the index of coincidence is 0.075, it has English-level bigram predictability, and phrases of up to 15 glyphs repeat.</p>
<p>Even so, no model turns it into English. Planted English of the same length still decodes with 18% of glyphs misread, so misreading alone cannot explain the failure. I also tested merged and split glyph classes, diacritic models, half-glyph letters, reversed and boustrophedon orders, phonetic English, ten European languages and Japanese romaji. All of them fail. The likeliest explanation is that the text is not letter-for-letter English. It may be a language the writer invented: they call it “this language” and say they are “new to the whole language creation thing”. If it is English, it uses a rule that the photos do not show.</p>
</div>

<h2 id="toc">Contents</h2>
<ol class="toc">
<li><a href="#post">The post and the people</a></li>
<li><a href="#pages">The two pages</a></li>
<li><a href="#script">How the script is written</a></li>
<li><a href="#glyphs">Glyph inventory</a></li>
<li><a href="#trans">Transcription</a></li>
<li><a href="#viz">Visualizer</a></li>
<li><a href="#stats">Statistics</a></li>
<li><a href="#attacks">What was tried</a></li>
<li><a href="#bench">Decoder / encoder workbench</a></li>
<li><a href="#concl">Conclusion and what would crack it</a></li>
<li><a href="#files">Files, methods and sources</a></li>
</ol>

<h2 id="post">1. The post and the people</h2>
<p>Post: <a href="https://www.reddit.com/r/Decoders/comments/1mtwd0u/got_bored_made_an_alphabet_curious_on_how_long_it/">reddit.com/r/Decoders/comments/1mtwd0u</a>, by <b>u/Patchwork1999</b>, created 2025-08-18 19:45 UTC: 14 points, 30 comments, two photos (<code>dpal1muaxtjf1.jpg</code>, <code>bt15xouaxtjf1.jpg</code>). Post text:</p>
<blockquote>If you need a hint It’s read kind of like a manga, that’s the best way to describe it.</blockquote>
<p>The poster's replies in the thread:</p>
<ul>
<li>To u/Positive-Bet-7889's joke decipherment (“The quick brown fox…”): “Definitely not”.</li>
<li>To u/ArchieOfRioGrande, who asked whether TH, SH and CH are single letters: “I don’t think it will matter too much, but it would be two separate consonants with one sound”.</li>
<li>To u/zincifre (“Is this the Gettysburg address?”): “Where would you even get that from?”, then “Hate to say it, but that’s incorrect”.</li>
<li>To u/dallamamemer and u/alistofthingsIhate, who saw Phyrexian in it: “It’s the same premise of being vertical and on a line, but I promise that’s where the similarities end”.</li>
<li>“This was done over three days on clean paper […] This language is inspired by Magic the Gathering’s Phyrexian language. It’s been a while since I’ve looked over it though and I pray that there’s little to no overlap. I’m new to the whole language creation thing, so this is my second or third one that I’ve done.”</li>
</ul>
<p>Other commenters: u/No-Resolution6127 (“is this english?”, unanswered), u/Reemixt (joke first line), u/Littlefieldsharks, u/BlackGoatSemen (“read from left to right?”), u/dicegoblin_E, u/Stardarker (asked if it is plain English with normal spaces, 1-to-1; unanswered), u/JazZero and u/icesedros (Ogham, bottom to top?), u/lasercolony (the dots at line ends are punctuation), u/Unhappy-Artichoke-62, u/ApprehensiveKey1469 (Klingon), u/AKeeneyedguy (Phyrexian), u/Financial-Nerve1741 (Ogham), u/KhromaT-T (“I bet the first letter is O”). No one posted a solution, and the poster never revealed one.</p>

<h2 id="pages">2. The two pages</h2>
<p>As posted, each photo shows a sheet of ruled notebook paper turned sideways: holes at the top, red margin line across the top, and 14 (page 1) or 12 (page 2) vertical columns. Each column is a pencil stem with glyphs on both sides. All analysis below uses the photo turned 90° counter-clockwise. Then the stems run left to right, the right-hand column of the photo becomes the top line, and the start of each column (at the margin) becomes the left end of each line.</p>
<div class="two">
<figure><img class="photo" src="img/p1_photo_small.jpg" alt="page 1 as posted"><figcaption class="small muted">Page 1 as posted (holes at top, columns read right to left).</figcaption></figure>
<figure><img class="photo" src="img/p1_rotated_small.jpg" alt="page 1 rotated"><figcaption class="small muted">Page 1 turned 90° counter-clockwise: line 1 at the top, read left to right.</figcaption></figure>
<figure><img class="photo" src="img/p2_photo_small.jpg" alt="page 2 as posted"><figcaption class="small muted">Page 2 as posted; its last two columns are scribbled out.</figcaption></figure>
<figure><img class="photo" src="img/p2_rotated_small.jpg" alt="page 2 rotated"><figcaption class="small muted">Page 2 turned. Full-size originals: <a href="source/page1_dpal1muaxtjf1.jpg">page 1</a>, <a href="source/page2_bt15xouaxtjf1.jpg">page 2</a>.</figcaption></figure>
</div>

<h2 id="script">3. How the script is written</h2>
<ul>
<li><b>Reading order.</b> Every column starts flush at the red margin and ends ragged, and the period-like dots sit at the ragged ends. So each column reads from the margin (top of the photo) down. Columns go right to left, as in a manga, which is the poster's hint. In the turned view, that is ordinary left-to-right, top-to-bottom reading. Reversing every line, reversing alternate lines and reversing small blocks all score lower than this order (<a href="#attacks">§8</a>).</li>
<li><b>Line frame.</b> Each line starts with a short “\\” tick on the stem and ends with a short tick or arrowhead. These are not counted as glyphs.</li>
<li><b>Punctuation.</b> A solid dot ● ends page 1 lines 3, 8, 12 and page 2 lines 3, 6, 7, 9, 12. A hollow circle ○ ends page 1 line 14, which is the end of page 1. They behave like full stops. In Phyrexian, sentences also open and close with marks.</li>
<li><b>Glyphs.</b> Each glyph is either a stroke pattern that crosses the stem (top part and bottom part together) or a mark on one side only. Glyphs mostly run on without visible word gaps. The gaps along a line form one continuous distribution, with no separate peak for word spaces.</li>
<li><b>Corrections.</b> Page 1 line 10 ends with faint erased glyphs (ignored). Page 2 line 12 has a messy, partly erased stretch. Page 2's last two columns are scribbled out entirely. Some strokes are retraced, which is why many <code>)</code> look bold or double.</li>
</ul>

<h2 id="glyphs">4. Glyph inventory</h2>
<p>There are 22 classes. Each token is a typing name that imitates the shape in the turned view. “Above” and “below” mean the side of the stem. Each “all n” link opens a sheet with every instance, labelled page/line/index.</p>
<table><tr><th></th><th>token</th><th>count</th><th>share</th><th>shape</th><th>catalog</th></tr>''' + cls_rows + '''</table>
<p class="small muted">Close calls: <code>)</code> (smooth, usually bold curve) and <code>|/</code> (thin, angled) swap places in one repeated phrase (page 1 line 2 vs line 11), yet together they would be 19.7% of the text, which is too much for one letter. <code>(</code> vs <code>|\\</code> vs <code>\\|</code> are also close. Some top and bottom marks stand at the same x (c over J, k over r, c over r) and may be single two-part glyphs (about 12 cases).</p>

<h2 id="trans">5. Transcription</h2>
<p>Here is every line in reading order (● and ○ = line-end dots). Machine-readable copy with x positions: <a href="work/transcription.json">work/transcription.json</a>; working copy: <a href="work/trans_v1.txt">work/trans_v1.txt</a>.</p>
<table class="trans"><tr><th>line</th><th>glyphs</th><th>sequence</th></tr>''' + trans_rows + '''</table>
<p class="small muted">Uncertain points: page 1 line 3 glyph at x≈1310 (partly under the dot, read g); page 1 line 5 has a tiny dot after the | at x≈600 and erased marks at 700–780; page 1 line 11 has an erased faint r near x≈656; page 2 line 1 has a faint r near x≈1005 that may be erased; page 2 line 5's two <code>(</code> at 1435/1473 end in a vertical tail and may be <code>\\|</code>; page 2 line 12 between x≈1080 and 1500 is messy.</p>

<h2 id="viz">6. Visualizer</h2>
<p>Each line is shown as a straightened strip with the transcription underneath. Hover over a glyph to light up every glyph of the same class on both pages. Click one to see its class sheet. The letter row uses the key currently set in the <a href="#bench">workbench</a>.</p>
<div class="ctl"><label><input type="checkbox" id="vzLetters" checked> show letters</label><label><input type="checkbox" id="vzBoxes" checked> show glyph boxes</label><span class="muted small" id="vzInfo">hover a glyph</span></div>
<div id="viz"></div>
<div id="catpop" class="card" style="display:none"><div class="label" id="catTitle"></div><img id="catImg" class="photo" alt=""></div>

<h2 id="stats">7. Statistics</h2>
<div class="two"><div>
<table>
<tr><td>glyphs (excluding dots)</td><td class="num">''' + str(N) + '''</td></tr>
<tr><td>classes</td><td class="num">22 (two seen once)</td></tr>
<tr><td>index of coincidence</td><td class="num">''' + '%.4f' % ic + '''</td></tr>
<tr><td>English, 686 letters</td><td class="num">≈0.066</td></tr>
<tr><td>unigram entropy</td><td class="num">4.007 bits (English sample 4.144)</td></tr>
<tr><td>conditional entropy H(next|glyph)</td><td class="num">3.093 bits</td></tr>
<tr><td>same for English, same line lengths</td><td class="num">3.115 (range 2.92–3.22)</td></tr>
<tr><td>same for the glyphs shuffled</td><td class="num">3.583</td></tr>
<tr><td>doubled glyphs</td><td class="num">23 of 660 pairs (English ≈3.3%)</td></tr>
<tr><td>Sukhotin “vowel-like” classes</td><td class="num">r ) | [ c (47% of text)</td></tr>
</table>
</div><div>
<p><b>Repeats.</b> The 15-glyph phrase <code>&lt; r &gt; c / r k g [ |/ r |/ g Y [</code> opens both page 1 line 9 and page 2 line 2. <code>| J ) Y [ ) X</code> occurs 4×. <code>&lt; ) |\\ ) J</code> occurs 5×. <code>X ) ( ( ) / [ J g</code> (page 1 line 2) is echoed as <code>X |/ ( ( |/ / [ J g</code> (page 1 line 11). Overall, the number of repeated 3- to 9-grams (192, 87, 51, 32, 20, 14, 10) lies inside the range of English samples of the same length.</p>
<p><b>Strong pairs.</b> <code>Y</code> is followed by <code>[</code> 11 of 12 times. <code>O</code> always comes after <code>r</code>. Half of all <code>J</code> and <code>|\\</code> are followed by <code>)</code>. Mirror pairs are frequent: <code>r k</code>/<code>k r</code> 12/12, <code>r |/</code>/<code>|/ r</code> 13/13.</p>
<p class="small">Top bigrams: ''' + bigr + '''.</p>
<p class="small">Top trigrams: ''' + trig + '''.</p>
</div></div>
<p>Taken together, these are the statistics of a real language written with one symbol per sound or letter: an English-shaped frequency curve, English-level bigram structure, and long repeats. That is why a substitution solver separates it cleanly from shuffled glyphs (a gap of about 2,000 points). It still never reaches readable text.</p>

<h2 id="attacks">8. What was tried</h2>
<p>All solver runs use an AZdecrypt-style homophonic simulated-annealing solver (<code>work/azsolve.c</code>, <code>work/azsolve27.c</code>). The 5-gram tables are Jarlve's English reddit v1912 table and his wortschatz language tables, plus tables built here for phonetic English, orthographic English and romaji (<code>work/build_tables.py</code>, <code>work/build_romaji.py</code>). “Null” is the same solver run on the same glyphs shuffled. Scores compare only within one table.</p>
<table><tr><th>model</th><th>tokens / symbols</th><th>best score</th><th>null</th><th>result</th><th>note</th></tr>''' + res_rows + '''</table>
<p class="small muted">Solver outputs are in <a href="work/results/">work/results/</a> (<code>o*.txt</code>). Cipher files are numbered by the class order in each <code>.syms.json</code>.</p>

<h2 id="bench">9. Decoder / encoder workbench</h2>
<p>Give each glyph class a letter, and the visualizer and the full text below update live. The preset “solver's best English” is the substitution solver's top key. It is <b>not</b> a solution: it reads as gibberish, and it is a starting point only. “Frequency order” assigns ETAOIN… by rank. A letter may be given to several classes (homophones).</p>
<div class="ctl"><button id="kBest">Solver's best English</button><button id="kFreq">Frequency order</button><button id="kClear">Clear</button></div>
<div class="keytab" id="keytab"></div>
<h3>Decoded text (current key)</h3>
<div class="out" id="decOut"></div>
<h3>Encoder (current key)</h3>
<p class="small muted">Type English. Each letter is drawn with the first class that the key maps to it; letters with no class show as “?”.</p>
<textarea id="encIn" rows="2">the quick brown fox</textarea>
<div class="out" id="encTok"></div>
<div class="encgrid" id="encImg"></div>

<h2 id="concl">10. Conclusion and what would crack it</h2>
<ul>
<li>The reading order and the glyph classes are sound. Planted-English controls show that a 22-class English substitution of this length decodes even when about 1 glyph in 6 is misread, but this text does not.</li>
<li>The text has every statistical sign of language. The most economical explanation is that it is not English spelled letter by letter. It may be the writer's own language: they describe it as “this language” and “my second or third one”. It may also be English in a scheme with a rule that is not visible, for example glyphs that stand for sounds or syllables in a way none of the tested respellings matches.</li>
<li>What would settle it: the writer's key, or a few words of plaintext. Even a confirmation that the text is English, or the first word, would allow a crib attack. The repeated phrases (<code>&lt; r &gt; c / r k g [ |/ r |/ g Y [</code>, <code>| J ) Y [ ) X</code>, <code>&lt; ) |\\ ) J</code>) are the obvious places to test a crib. Asking the writer whether the text is in English is the cheapest next step.</li>
<li>Smaller open questions: whether the ~12 stacked top/bottom marks are single glyphs; whether <code>)</code> and <code>|/</code> are one letter drawn two ways (their swap in page 1 lines 2 and 11 suggests it); and whether the pencil joints in the stems mark word breaks. The joints are visible in places, but automatic detection is too noisy (<code>work/joints.py</code>).</li>
</ul>

<h2 id="files">11. Files, methods and sources</h2>
<ul>
<li><code>source/</code>: the two photos as downloaded.</li>
<li><code>work/strips.py</code>, <code>work/rot.py</code>, <code>work/p1_lines.json</code>, <code>work/p2_lines.json</code>: turn the photos, fit each stem, and write straightened strips. <code>work/trans_v1.txt</code> is the transcription, as glyph@x; <code>work/transcription.json</code> is the same as JSON.</li>
<li><code>work/catalog.py</code>, <code>work/zcat2.py</code>: class sheets (<code>img/catalog/</code>). <code>work/stats.py</code>, <code>work/repeats.py</code>, <code>work/sukhotin.py</code>, <code>work/rep_profile.py</code>: statistics.</li>
<li><code>work/tonum.py</code>, <code>work/mergepairs.py</code>, <code>work/diac.py</code>, <code>work/reorder.py</code>, <code>work/halves.py</code>, <code>work/autosplit.py</code>, <code>work/plant_noise.py</code>, <code>work/shuf.py</code>: solver inputs, model variants, controls and nulls. <code>work/azsolve.c</code> and <code>work/azsolve27.c</code>: the solver.</li>
<li><code>work/build_tables.py</code>: phonetic and orthographic English 5-grams. <code>work/build_romaji.py</code>: romaji 5-grams. <code>work/build_report.py</code>: this page.</li>
</ul>
<p><b>Sources.</b> Post and comments: <a href="https://www.reddit.com/r/Decoders/comments/1mtwd0u/got_bored_made_an_alphabet_curious_on_how_long_it/">r/Decoders 1mtwd0u</a> (u/Patchwork1999 and the commenters named in §1). Phyrexian script: <a href="https://mtg.wiki/page/Phyrexian_language">MTG Wiki, Phyrexian language</a>; <a href="https://sites.google.com/view/phytran/faq">Phytran FAQ</a>; <a href="https://fxbuson.github.io/PhyrexianDictionary/tutorial?chapter=0">fxbuson's Phyrexian Dictionary tutorial</a> (a phonemic alphabet written along a vertical line, with sentence-start and sentence-end marks and diacritics to either side); <a href="https://magic.wizards.com/en/news/feature/a-breakthrough-in-phyrexian-language-and-communications">Wizards of the Coast, “A breakthrough in Phyrexian language and communications”</a>. Language models: AZdecrypt n-gram tables by Jarlve (English reddit v1912; wortschatz Danish, Dutch, English, Finnish, French, German, Italian, Portuguese, Spanish, Swedish); <a href="https://github.com/cmusphinx/cmudict">CMU Pronouncing Dictionary</a>; 30 <a href="https://www.gutenberg.org/">Project Gutenberg</a> books; <a href="https://www.aozora.gr.jp/">Aozora Bunko</a> texts by Natsume Sōseki (<i>Kokoro</i>, <i>Botchan</i>, <i>I Am a Cat</i>), Akutagawa Ryūnosuke (<i>Rashōmon</i>), Miyazawa Kenji (<i>Night on the Galactic Railroad</i>) and Dazai Osamu (<i>No Longer Human</i>, <i>Run, Melos!</i>), romanised with <a href="https://github.com/miurahr/pykakasi">pykakasi</a>.</p>
</main>
<script>
const DATA = ''' + json.dumps(DATA) + ''';
''' + open(os.path.join(HERE, 'report.js')).read() + '''
</script>
</body>
</html>
'''
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(page)
print('wrote index.html', len(page))
