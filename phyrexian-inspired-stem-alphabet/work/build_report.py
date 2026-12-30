# Build ../index.html (single-file report) from trans_v2.txt, latin_reading.txt, strips_meta.json and the notes below.
# Round 1 (29 Dec 2026, English attempts) is kept as history; round 2 (30 Dec 2026) found the language: Latin.
import json, os, collections, math, html
from report_key import SAFE, LATIN

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

DESC = {
    'r': 'below only: short stroke down-left from the stem, then straight down (like a hooked Γ)',
    ')': 'crossing: one smooth curve, top above the stem, bottom sweeping down-left; usually bold or retraced',
    '|/': 'crossing: straight vertical above, a kink at the stem, straight diagonal down-left below',
    'g': 'crossing: V-shaped loop above the stem, stem-line below that turns right (stick-figure shape)',
    '|': 'crossing: plain short vertical bar through the stem',
    'c': 'above only: hook up from the stem, then to the right (┌)',
    "c'": 'like c, but in most instances the stroke also runs below the stem; 2 or 3 of the 9 look like plain c',
    '[': 'crossing: box open to the right, the stem as its middle bar (looks like E)',
    '<': 'crossing: chevron pointing back along the line (arms up-right and down-right)',
    'J': 'below only: down from the stem, then hooking left (┘)',
    'k': 'above only: vertical with a short diagonal (half of a k)',
    '/': 'crossing: long straight slash',
    '>': 'crossing: chevron pointing forward (arms up-left and down-left)',
    'X': 'crossing: two strokes crossing on the stem',
    '|\\': 'crossing: vertical above, a kink at the stem, diagonal down-right below',
    'Y': 'crossing: V above, vertical below; always followed by [ (qu)',
    'L': 'below only: down from the stem, then right (└); used as a comma',
    '(': 'crossing: smooth curved backslash (top up-left, bottom down-right)',
    '\\|': 'crossing: diagonal up-left above, vertical below',
    'O': 'crossing: long backslash with a small ring on the stem (Ø); always after r (ex)',
    '\\': 'crossing: long straight backslash',
    '/|': 'crossing: diagonal up-right above, vertical below (1 instance)',
    '|_': 'below only: short vertical (1 instance, page 2 line 1); not read',
}
EN_TRANSLATION = [
    # (Latin as written, with slips marked, English)
    ('Olim, ante omnia bella nostra, difficultates et mortes, nihil erat.',
     'Once, before all our wars, difficulties and deaths, there was nothing.'),
    ('Diceretur fortasse nihili existentiam alicuius rei significare debere, sed nulla alia via mihi est explicandi nihil omnino fuisse, aliquid excludens.',
     'It might perhaps be said that the existence of nothing must mean the existence of something. But I have no other way of explaining that there was nothing at all, with anything at all ruled out.'),
    ('Nemo certus est quamdiu hoc nihili tempus duret, quia difficult<span class="slip">[a]</span>tes experti sumus in<span class="slip">[v]</span>eniendo testimon<span class="slip">u→i</span>a ocularia ex illo tempore.',
     'No one is certain how long this time of nothing lasted, because we have had difficulty finding eyewitness accounts from that time.'),
    ('Quod autem certi sumus est ex nihilo tandem aliquid natum esse.',
     'What we are certain of, however, is that out of nothing, at last, something was born.'),
    ('<span class="unc">[page 2 line 1, not read: “caout ? n vir nomine saoluse”]</span> nemo certus est quomodo, quando, quid, aut cur aliquid cr<span class="slip">au→ea</span>tum sit.',
     '<span class="unc">[…]</span> no one is certain how, when, what, or why something was created.'),
    ('Nostra theoria personalis est vacuum aeterni nihili valde taedio affectum esse et aliquid creare decrevisse.',
     'Our personal theory is that the void of eternal nothingness became very bored and decided to create something.'),
    ('Hoc aliquid forte homo erat.', 'This something was perhaps a human being.'),
    ('Post aliquod tempus tamen, coepit taedio vehementi affici et solitudine.',
     'After some time, however, he began to suffer from intense boredom and loneliness.'),
    ('Cum haec solitudinis sensatio cresceret, amicos habere cupiebat, sed illi ficti non suffic<span class="slip">[ie]</span>bant.',
     'As this feeling of loneliness grew, he wanted to have friends, but those imaginary ones were not enough.'),
]
# Writer's slips (the glyphs are clear; the Latin is wrong)
SLIPS = [
    ('p1 L3', 'nihil erat<b>t</b>.', 'an extra t (g) under the heavy full stop; the dot seems to strike it out'),
    ('p1 L11', 'difficult<b>_</b>tes', 'difficultates: the a between the two t is missing'),
    ('p1 L11', 'in<b>_</b>eniendo', 'inveniendo: no v'),
    ('p1 L12', 'testimon<b>u</b>a', 'testimonia: [ (u) written for ) (i)'),
    ('p2 L3', 'cr<b>au</b>tum', 'creatum: | [ (a u) written where r | (e a) belongs'),
    ('p2 L12', 'suffic<b>__</b>bant', 'sufficiebant: no i e; this is the messy, partly erased stretch'),
]
# My round-1 misclassifications, fixed in trans_v2.txt (ids = page.line.index)
FIXES = [
    ('c → c\' (p)', 9, '1.7.16 1.10.9 1.11.14 1.12.27 2.4.13 2.8.0 2.8.14 2.8.26 2.11.24',
     'p was hidden inside c: explicandi, tempus ×2, experti, tempore, personalis, post, cupiebat'),
    ('|/ → ) (i)', 9, '1.4.18 1.4.22 1.6.1 1.11.1 1.11.4 1.11.24 2.4.11 2.8.27 2.11.25',
     'thin smooth curves read as |/; nihili, significare, difficultates, theoria, coepit, cupiebat'),
    (') → |/ (s)', 2, '1.6.18 2.10.18', 'kinked strokes read as ); sed, sensatio'),
    ('|\\ → ( (f)', 4, '2.7.10 2.12.7 2.12.17 2.12.18', 'smooth arcs read as |\\; forte, ficti, sufficiebant'),
    ('Y → g (t)', 1, '2.8.28', 'coepit: a g squeezed against the margin'),
    ('\\| → Y (q)', 1, '2.7.6', 'aliquid'),
    ('|/ → r (e)', 1, '2.11.26', 'cupiebat: an r crossed by the red margin line'),
]
# Round-1 attempts (all on the 22-class trans_v1.txt, all assuming English or another modern language)
RESULTS = [
    ('Planted English control (same line lengths, 21 symbols)', '647 / 21', '17,314', '-', 'solved 99.2%', 'solver and 5-gram table work on this length'),
    ('Planted English + 17.8% look-alike misreadings', '686 / 22', '13,765', '-', 'readable', 'so ordinary transcription noise could not explain a failure'),
    ('English, glyph = letter (22 classes)', '686 / 22', '12,511', '10,399-10,745', 'gibberish', 'stable over restarts'),
    ('English with word spaces; every line reversed; boustrophedon; block reversals', '686 / 22', '11,082-16,286', '-', 'gibberish', 'forward reading stays best'),
    ('Merged pairs (Y+[, r+O, J+), …); sharp/round split of c; k-means splits', '620-686 / 22-48', '12,696-13,198', '10,626-12,053', 'gibberish', 'the c split was the right idea (it is o / p) but English cannot use it'),
    ('One-sided marks as diacritics; top/bottom halves as separate letters', '480-1,163 / 20-85', '14,186-14,424', '13,198-13,437', 'gibberish', 'overfitting'),
    ('Cribs THE and "garden and"', '686 / 22', '11,830 / 12,147', '-', 'rejected', ''),
    ('Wortschatz 5-grams: 10 European languages', '686 / 22', 'per-language scales', '-', 'all gibberish', 'Latin was not among them'),
    ('Phonetic English (CMUdict), Japanese romaji', '686 / 22', '6,430 / 11,731', '-', 'gibberish', ''),
]

lines = []
for ln in open(os.path.join(HERE, 'trans_v2.txt')):
    p = ln.split()
    if len(p) < 3:
        continue
    gl = [[q.rsplit('@', 1)[0], int(q.rsplit('@', 1)[1])] for q in p[2:]]
    lines.append({'id': '%s_%s' % (p[0], p[1]), 'page': int(p[0][1]), 'line': int(p[1]), 'glyphs': gl})
meta = json.load(open(os.path.join(HERE, 'strips_meta.json')))
for L in lines:
    m = meta[L['id']]
    L.update({'img': m['file'], 'x0': m['x0'], 'w': m['w'], 'h': m['h']})
reading = {}
for ln in open(os.path.join(HERE, 'latin_reading.txt')):
    if ln.startswith('#') or not ln.strip():
        continue
    p = ln.split(None, 2)
    reading[(int(p[0][1]), int(p[1]))] = p[2].strip()

json.dump({'source': 'https://www.reddit.com/r/Decoders/comments/1mtwd0u/',
           'language': 'Latin', 'key': LATIN,
           'orientation': 'photo turned 90 deg counter-clockwise: stems run left to right; page photo columns right-to-left = lines top-to-bottom',
           'x_units': 'pixels along the straightened stem strip of each line (strips.py)',
           'marks': {'.': 'solid dot = full stop', 'o': 'hollow circle at the end of page 1'},
           'lines': [{'page': L['page'], 'line': L['line'], 'latin': reading.get((L['page'], L['line'])),
                      'glyphs': [{'g': a, 'x': x, 'letter': LATIN.get(a)} for a, x in L['glyphs']]} for L in lines]},
          open(os.path.join(HERE, 'transcription.json'), 'w'), indent=1, ensure_ascii=False)

seq = [[a for a, x in L['glyphs'] if a not in ('.', 'o')] for L in lines]
flat = [a for t in seq for a in t]
cnt = collections.Counter(flat)
N = len(flat)
ic = sum(v * (v - 1) for v in cnt.values()) / (N * (N - 1))
bg = collections.Counter(); tg = collections.Counter()
for t in seq:
    bg.update(zip(t, t[1:])); tg.update(zip(t, t[1:], t[2:]))
order = sorted(cnt, key=lambda a: (LATIN[a] if LATIN[a].isalpha() else '{' + LATIN[a]))
classes = [{'g': a, 'n': cnt[a], 'safe': SAFE[a], 'desc': DESC[a], 'let': LATIN[a]} for a in order]

langid = [json.loads(l) for l in open(os.path.join(HERE, 'results/langid/langid_v1.jsonl'))]
langid2 = {r['name']: r for r in (json.loads(l) for l in open(os.path.join(HERE, 'results/langid/langid_v2.jsonl')))}
robust = sorted([r for r in langid if r['train'] >= 20000], key=lambda r: -r['z'])
LNAME = {'lat': 'Latin', 'ilo': 'Ilocano', 'ceb': 'Cebuano', 'aze': 'Azerbaijani', 'ile': 'Interlingue (Occidental)',
         'heb': 'Hebrew (romanised)', 'bre': 'Breton', 'bos': 'Bosnian', 'vol': 'Volapük', 'gla': 'Scottish Gaelic',
         'eus': 'Basque', 'nno': 'Norwegian Nynorsk', 'por': 'Portuguese', 'lfn': 'Lingua Franca Nova', 'ita': 'Italian',
         'ina': 'Interlingua', 'fra': 'French', 'spa': 'Spanish', 'epo': 'Esperanto', 'eng': 'English', 'tok': 'Toki Pona',
         'deu': 'German', 'jpn': 'Japanese (Hepburn romaji)', 'eng_phon_coarse': 'English, phonetic (CMUdict, coarse vowels)',
         'eng_phon_naive': 'English, phonetic (naive respelling)', 'eng_phon_39': 'English, phonemes (39 ARPAbet symbols)',
         'eng_phon_36dig': 'English, phonemes (36, th/sh/ch as two letters)'}
show = robust[:12] + [r for r in robust[12:] if r['name'] in ('ita', 'spa', 'fra', 'epo', 'eng', 'tok', 'deu', 'jpn', 'eng_phon_coarse', 'eng_phon_39', 'eng_phon_36dig', 'eng_phon_naive')]
rank = {r['name']: i + 1 for i, r in enumerate(robust)}


def esc(s):
    return html.escape(str(s))


lid_rows = ''.join(
    '<tr><td class="num">%d</td><td>%s <span class="muted small">%s</span></td><td class="num">%s</td><td class="num">%d</td><td class="num"><b>%.2f</b></td><td class="num">%s</td><td class="mono small">%s…</td></tr>'
    % (rank[r['name']], esc(LNAME.get(r['name'], r['name'])), esc(r['name']), '{:,}'.format(r['train']), r['n'], r['z'],
       '%.2f' % langid2[r['name']]['z'] if r['name'] in langid2 else '', esc(r['plain'][:48]))
    for r in show)

css = open(os.path.join(HERE, 'report.css')).read()

key_rows = ''.join(
    '<tr><td class="let">%s</td><td><img class="g" src="img/glyphs/%s.jpg" alt=""></td><td class="tok mono">%s</td><td class="num">%d</td><td class="num">%.1f%%</td><td>%s</td><td><a href="img/catalog/%s.jpg">all %d</a></td></tr>'
    % (esc(c['let']), c['safe'], esc(c['g']), c['n'], 100 * c['n'] / N, esc(c['desc']), c['safe'], c['n'])
    for c in classes)

trans_rows = ''.join(
    '<tr><td class="mono">p%d L%d</td><td class="mono seqcell">%s<div class="latline">%s</div></td><td class="small"><i>%s</i></td></tr>'
    % (L['page'], L['line'],
       esc(' '.join(a if a not in ('.', 'o') else ('●' if a == '.' else '○') for a, x in L['glyphs'])),
       esc(''.join(LATIN.get(a, '?') for a, x in L['glyphs'])),
       esc(reading.get((L['page'], L['line']), '')) if '???' not in reading.get((L['page'], L['line']), '') else 'not read')
    for L in lines)

tr_rows = ''.join('<tr><td class="la">%s</td><td>%s</td></tr>' % (la, en) for la, en in EN_TRANSLATION)
slip_rows = ''.join('<tr><td class="mono">%s</td><td class="mono">%s</td><td>%s</td></tr>' % (a, b, esc(c)) for a, b, c in SLIPS)
fix_rows = ''.join('<tr><td class="mono nw">%s</td><td class="num">%d</td><td class="mono small">%s</td><td class="small">%s</td></tr>' % (esc(a), n, esc(ids), esc(w)) for a, n, ids, w in FIXES)
res_rows = ''.join('<tr><td>%s</td><td class="num">%s</td><td class="num">%s</td><td class="num">%s</td><td>%s</td><td class="small">%s</td></tr>'
                   % tuple(esc(v) for v in r) for r in RESULTS)
bigr = ', '.join('<code>%s %s</code> (%s%s) %d' % (esc(a), esc(b), esc(LATIN[a]), esc(LATIN[b]), v) for (a, b), v in bg.most_common(14))
trig = ', '.join('<code>%s</code> (%s) %d' % (esc(' '.join(k)), esc(''.join(LATIN[x] for x in k)), v) for k, v in tg.most_common(10))

latin_text = ' '.join(la for la, en in EN_TRANSLATION)
english_text = ' '.join(en for la, en in EN_TRANSLATION)

DATA = {'lines': lines, 'classes': classes, 'best': {a: LATIN[a] for a in cnt}}

page = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Phyrexian-inspired stem alphabet (r/Decoders 1mtwd0u): solved, Latin</title>
<style>
''' + css + '''
</style>
</head>
<body>
<main>
<h1>Phyrexian-inspired stem alphabet</h1>
<p class="sub">r/Decoders post 1mtwd0u by u/Patchwork1999, 18 August 2025: “Got bored, made an alphabet, curious on how long it will take people to crack it”. Attempted 29 December 2026 (English: failed); solved 30 December 2026 (Latin).</p>

<div class="card status ok">
<div class="label">Status: solved. The language is Latin.</div>
<p>The alphabet is a simple substitution: one glyph per Latin letter, written along a vertical stem, with a comma glyph and dots for full stops. The two pages hold 686 glyphs and nine Latin sentences. They tell the start of a creation story: once there was nothing; the void of eternal nothingness grew bored and made something, perhaps a human being; he grew lonely and wanted friends, “but the imaginary ones were not enough”. The page then breaks off; its last two columns are scribbled out.</p>
<p>Round 1 failed because it tried English. Round 2 ran the same solver against 106 languages (from Tatoeba) and four phonetic forms of English. Latin was the only language that turned the glyphs into readable text. Its calibrated fit score <i>z</i> is 0.73 on the old transcription and 0.90 on the corrected one; a true match scores about 1, and no other language with enough training text scores above 0.58. Reading the Latin then showed 27 glyphs I had sorted into the wrong class, and six slips by the writer. One line (page 2, line 1) is still not read.</p>
</div>

<h2 id="toc">Contents</h2>
<ol class="toc">
<li><a href="#post">The post and the people</a></li>
<li><a href="#solution">The text: Latin and English</a></li>
<li><a href="#key">The key (glyph inventory)</a></li>
<li><a href="#langid">How the language was found</a></li>
<li><a href="#fixes">Corrections: my misreadings and the writer's slips</a></li>
<li><a href="#pages">The two pages</a></li>
<li><a href="#script">How the script is written</a></li>
<li><a href="#trans">Transcription with Latin</a></li>
<li><a href="#viz">Visualizer</a></li>
<li><a href="#stats">Statistics</a></li>
<li><a href="#attacks">Round 1: the English attempts</a></li>
<li><a href="#bench">Decoder / encoder workbench</a></li>
<li><a href="#open">Open points</a></li>
<li><a href="#files">Files, methods and sources</a></li>
</ol>

<h2 id="post">1. The post and the people</h2>
<p>Post: <a href="https://www.reddit.com/r/Decoders/comments/1mtwd0u/got_bored_made_an_alphabet_curious_on_how_long_it/">reddit.com/r/Decoders/comments/1mtwd0u</a>, by <b>u/Patchwork1999</b>, created 2025-08-18 19:45 UTC: 14 points, 30 comments, two photos (<code>dpal1muaxtjf1.jpg</code>, <code>bt15xouaxtjf1.jpg</code>). Post text:</p>
<blockquote>If you need a hint It’s read kind of like a manga, that’s the best way to describe it.</blockquote>
<p>The poster's replies in the thread:</p>
<ul>
<li>To u/Positive-Bet-7889's joke decipherment (“The quick brown fox…”): “Definitely not”.</li>
<li>To u/ArchieOfRioGrande, who asked whether TH, SH and CH are single letters: “I don’t think it will matter too much, but it would be two separate consonants with one sound”. This fits Latin: <i>theoria</i> is written t + h.</li>
<li>To u/zincifre (“Is this the Gettysburg address?”): “Where would you even get that from?”, then “Hate to say it, but that’s incorrect”.</li>
<li>To u/dallamamemer and u/alistofthingsIhate, who saw Phyrexian in it: “It’s the same premise of being vertical and on a line, but I promise that’s where the similarities end”.</li>
<li>“This was done over three days on clean paper […] This language is inspired by Magic the Gathering’s Phyrexian language. It’s been a while since I’ve looked over it though and I pray that there’s little to no overlap. I’m new to the whole language creation thing, so this is my second or third one that I’ve done.”</li>
</ul>
<p>Other commenters: u/No-Resolution6127 (“is this english?”, unanswered; it was not), u/Reemixt (joke first line), u/Littlefieldsharks, u/BlackGoatSemen (“read from left to right?”), u/dicegoblin_E, u/Stardarker (asked if it is plain English with normal spaces, 1-to-1; unanswered), u/JazZero and u/icesedros (Ogham, bottom to top?), u/lasercolony (the dots at line ends are punctuation: correct, they are full stops), u/Unhappy-Artichoke-62, u/ApprehensiveKey1469 (Klingon), u/AKeeneyedguy (Phyrexian), u/Financial-Nerve1741 (Ogham), u/KhromaT-T (“I bet the first letter is O”: correct, the text begins <i>Olim</i>). No one posted a solution in the thread, and the poster never revealed one.</p>

<h2 id="solution">2. The text: Latin and English</h2>
<p>The Latin is given as written, sentence by sentence, with the writer's slips marked: <span class="slip">[a]</span> = a missing letter, <span class="slip">u→i</span> = a wrong letter (details in <a href="#fixes">§5</a>). The English translation is mine. The Latin reads like a careful learner's or a translation tool's rendering of an English original (<i>sensatio</i>, <i>theoria personalis</i>, <i>testimonia ocularia</i> for “eyewitness accounts”).</p>
<table class="tr"><tr><th>Latin</th><th>English</th></tr>''' + tr_rows + '''</table>
<h3>Plain English, in one piece</h3>
<blockquote>''' + english_text + '''</blockquote>

<h2 id="key">3. The key (glyph inventory)</h2>
<p>There are 23 glyph classes: 20 letters of the Latin alphabet, a comma, one unread glyph, and <i>g</i>, which occurs once (<i>significare</i>). Letters the text never needs (j, k, w, y, z) do not occur, so their glyphs are unknown. Each token is a typing name that imitates the shape in the turned view (<a href="#pages">§6</a>). “Above” and “below” mean the side of the stem. Each “all n” link opens a sheet with every instance, labelled page, line and index.</p>
<table><tr><th>Latin</th><th></th><th>token</th><th>count</th><th>share</th><th>shape</th><th>sheet</th></tr>''' + key_rows + '''</table>
<p class="small muted">The full stop is a solid dot ● at the end of a line; a hollow circle ○ ends page 1. Every line starts with a short “\\” tick and ends with a short tick or arrowhead; these are frame marks, not letters. Words are not separated. Line ends always fall at word ends.</p>

<h2 id="langid">4. How the language was found</h2>
<p>After round 1, the glyph statistics were known to be those of a real language, but not English. Two checks that do not depend on the key pointed toward a vowel-rich language:</p>
<ul>
<li>A two-state hidden Markov model (Baum–Welch) split the classes into a “vowel-like” group (<code>r ) [ | c L</code>, about 45% of the text) and the rest. Consonant-like glyphs followed each other only 24% of the time; in English, consonants follow consonants about 45% of the time. In the solution, that group is e, i, u, a, o and the comma. Sukhotin's vowel algorithm gave the same group.</li>
<li>One-sided marks do not behave like diacritics: runs of up to 11 full glyphs occur with no mark, so it is not an abugida.</li>
</ul>
<p><b>Language identification with the solver.</b> I built a letter n-gram table (4-grams if the corpus had 300,000 letters or more, otherwise 3-grams) for each language in the <a href="https://tatoeba.org/">Tatoeba</a> sentence collection that had enough text: up to 50,000 sentences each, romanised (<a href="https://pypi.org/project/Unidecode/">unidecode</a>; <a href="https://github.com/miurahr/pykakasi">pykakasi</a> for Japanese; <a href="https://github.com/mozillazg/python-pinyin">pypinyin</a> for Chinese; <a href="https://github.com/indic-transliteration/indic_transliteration_py">indic_transliteration</a> for Hindi, Marathi, Bengali, Tamil and Telugu). I also built four phonetic forms of English from the <a href="https://github.com/cmusphinx/cmudict">CMU Pronouncing Dictionary</a>. That made 110 models. Each model ran the same homophonic solver (<code>work/azsolveA.c</code>, 6 restarts × 3 million iterations) three times: on the glyph text, on the same glyphs shuffled (a null), and on a 686-letter passage of that language held out of its table and enciphered (a control). The score <i>z</i> = (real − null) / (control − null) puts every language on one scale. The true language should come out near 1.</p>
<p>The table shows the top 12 of the 90 models with at least 20,000 training letters, then a selection of others. <i>z</i> (v1) is on the round-1 transcription and <i>z</i> (v2) on the corrected one. Models with tiny corpora (for example Northern Sami, 54 letters) can reach high <i>z</i> by overfitting, so they are left out. Their outputs are not text.</p>
<table><tr><th>rank</th><th>model</th><th>training letters</th><th>n</th><th>z (v1)</th><th>z (v2)</th><th>start of the solver's output on v1</th></tr>''' + lid_rows + '''</table>
<p>Only Latin produced words: <i>olim … ante omnia bella nostra … difficultates et mortes … nihil erat</i>. Its first solve already read as continuous Latin, with errors that fell into patterns. o and p shared one glyph, i and s were mixed on some glyphs, and x and the comma came out as r and e. Reading the Latin line by line (<code>work/latin_reading.txt</code>) and aligning it with the glyphs (<code>work/align_latin.py</code>) located every disagreement. The glyph images then showed which disagreements were mine and which were the writer's (<a href="#fixes">§5</a>). A blind re-solve of the corrected transcription with the Latin table converged on all 12 restarts to the key in §3, with <i>p</i> as a class of its own. The only differences were the rare <i>x</i> (6 instances, read as m), the comma (read as e: the solver has no comma) and the unread <code>|_</code>.</p>
<p class="small muted">A key-free syllable-shape check (<code>work/syllable_fingerprint.py</code>: Sukhotin vowels, vowel share, consonant-after-consonant and vowel-after-vowel rates, compared with 686-letter samples of every language) did <b>not</b> single out Latin. Latin ranked 28th, and Breton matched best. It ruled out only strict consonant-vowel languages such as Japanese, Toki Pona and Maori (<code>work/results/langid/syllable_fingerprint_v1.json</code>). The solver test decided it. In round 1, Latin was simply not among the ten language tables.</p>

<h2 id="fixes">5. Corrections: my misreadings and the writer's slips</h2>
<h3>Glyphs I had put in the wrong class (fixed in <code>work/trans_v2.txt</code>)</h3>
<table><tr><th>change</th><th>count</th><th>instances (page.line.index)</th><th>what it fixes</th></tr>''' + fix_rows + '''</table>
<p class="small">Round 1 had already flagged most of these as “close calls”: <code>)</code> vs <code>|/</code> and <code>(</code> vs <code>|\\</code>, and c sharp vs round. The Latin settles them. <i>i</i> and <i>f</i> are smooth curves. <i>s</i> and <i>h</i> have a kink where they cross the stem.</p>
<h3>Slips by the writer (the glyphs are clear, the Latin is wrong)</h3>
<table><tr><th>line</th><th>as written</th><th>intended</th></tr>''' + slip_rows + '''</table>

<h2 id="pages">6. The two pages</h2>
<p>As posted, each photo shows a sheet of ruled notebook paper turned sideways: holes at the top, red margin line across the top, and 14 (page 1) or 12 (page 2) vertical columns. Each column is a pencil stem with glyphs on both sides. All analysis below uses the photo turned 90° counter-clockwise. Then the stems run left to right, the right-hand column of the photo becomes the top line, and the start of each column (at the margin) becomes the left end of each line.</p>
<div class="two">
<figure><img class="photo" src="img/p1_photo_small.jpg" alt="page 1 as posted"><figcaption class="small muted">Page 1 as posted (holes at top, columns read right to left).</figcaption></figure>
<figure><img class="photo" src="img/p1_rotated_small.jpg" alt="page 1 rotated"><figcaption class="small muted">Page 1 turned 90° counter-clockwise: line 1 at the top, read left to right.</figcaption></figure>
<figure><img class="photo" src="img/p2_photo_small.jpg" alt="page 2 as posted"><figcaption class="small muted">Page 2 as posted; its last two columns are scribbled out.</figcaption></figure>
<figure><img class="photo" src="img/p2_rotated_small.jpg" alt="page 2 rotated"><figcaption class="small muted">Page 2 turned. Full-size originals: <a href="source/page1_dpal1muaxtjf1.jpg">page 1</a>, <a href="source/page2_bt15xouaxtjf1.jpg">page 2</a>.</figcaption></figure>
</div>

<h2 id="script">7. How the script is written</h2>
<ul>
<li><b>Reading order.</b> Every column starts flush at the red margin and ends ragged, and the full stops sit at the ragged ends. So each column reads from the margin (top of the photo) down, and the columns go right to left, as in a manga, which is the poster's hint. In the turned view, that is ordinary left-to-right, top-to-bottom reading.</li>
<li><b>Line frame.</b> Each line starts with a short “\\” tick on the stem and ends with a short tick or arrowhead.</li>
<li><b>Punctuation.</b> A solid dot ● (full stop) ends page 1 lines 3, 8, 12 and page 2 lines 3, 6, 7, 9, 12. A hollow circle ○ ends page 1 line 14, the end of page 1, where a sentence also ends. The glyph <code>L</code> (└ below the stem) is a comma, in every one of its 11 places.</li>
<li><b>Letters.</b> Each letter is either a stroke pattern that crosses the stem or a mark on one side only. The one-sided marks are e (<code>r</code>), l (<code>J</code>), o (<code>c</code>), r (<code>k</code>) and the comma (<code>L</code>). A mark above and a mark below often stand at the same point on the stem (o over l, r over e), but they are still two letters in sequence. There are no word gaps.</li>
<li><b>Corrections.</b> Page 1 line 10 ends with faint erased glyphs (ignored). Page 2 line 12 has a messy, partly erased stretch. Page 2's last two columns are scribbled out entirely.</li>
</ul>

<h2 id="trans">8. Transcription with Latin</h2>
<p>Every line in reading order: the glyph tokens, then each glyph's letter under the key, then the intended Latin. Machine-readable copy with x positions and letters: <a href="work/transcription.json">work/transcription.json</a>. Working copies: <a href="work/trans_v2.txt">work/trans_v2.txt</a> (corrected) and <a href="work/trans_v1.txt">work/trans_v1.txt</a> (round 1).</p>
<table class="trans"><tr><th>line</th><th>glyphs / letters</th><th>Latin</th></tr>''' + trans_rows + '''</table>

<h2 id="viz">9. Visualizer</h2>
<p>Each line is shown as a straightened strip with the transcription underneath. Hover over a glyph to light up every glyph of the same class on both pages. Click one to see its class sheet. The letter row uses the key currently set in the <a href="#bench">workbench</a>; it starts with the Latin key.</p>
<div class="ctl"><label><input type="checkbox" id="vzLetters" checked> show letters</label><label><input type="checkbox" id="vzBoxes" checked> show glyph boxes</label><span class="muted small" id="vzInfo">hover a glyph</span></div>
<div id="viz"></div>
<div id="catpop" class="card" style="display:none"><div class="label" id="catTitle"></div><img id="catImg" class="photo" alt=""></div>

<h2 id="stats">10. Statistics</h2>
<div class="two"><div>
<table>
<tr><th></th><th>glyphs (v2)</th><th>Latin, 675 letters</th></tr>
<tr><td>symbols (excluding dots)</td><td class="num">''' + str(N) + '''</td><td class="num"></td></tr>
<tr><td>index of coincidence</td><td class="num">''' + '%.4f' % ic + '''</td><td class="num">0.073 (0.069–0.087)</td></tr>
<tr><td>unigram entropy</td><td class="num">4.047 bits</td><td class="num">3.965 (3.78–4.07)</td></tr>
<tr><td>H(next | glyph)</td><td class="num">3.035 bits</td><td class="num">2.977 (2.26–3.25)</td></tr>
</table>
<p class="small muted">Latin reference: 200 random 675-letter stretches of the Tatoeba Latin sentences (j written as i). Round 1 compared the glyphs with English (IC ≈0.066, H(next | glyph) 3.115) and found them a good match, which is why English looked plausible.</p>
</div><div>
<p><b>Repeats, now explained.</b> The 15-glyph phrase that opens page 1 line 9 and page 2 line 2 is <i>nemo certus est q…</i> (“no one is certain”). <code>| J ) Y [ ) X</code> is <i>aliquid</i> (5 times). <code>&lt; ) |\\ ) J</code> is <i>nihil</i> (6 times).</p>
<p><b>Strong pairs, now explained.</b> <code>Y</code> is always followed by <code>[</code>: <i>qu</i>. <code>O</code> always comes after <code>r</code>: <i>ex</i>. <code>J )</code> is <i>li</i>, as in <i>aliquid</i>, <i>nihil</i>, <i>solitudine</i>. The “mirror pairs” <code>r k</code> / <code>k r</code> are <i>er</i> / <i>re</i>.</p>
<p class="small">Top bigrams: ''' + bigr + '''.</p>
<p class="small">Top trigrams: ''' + trig + '''.</p>
</div></div>

<h2 id="attacks">11. Round 1: the English attempts</h2>
<p>Round 1 (29 December 2026) assumed English, or another modern language with a ready-made table. Every model failed, which was correct, since the text is Latin. The planted controls showed that the solver and the transcription were good enough. The missing piece was the language. Scores compare only within one table; “null” is the solver on the same glyphs shuffled. Solver outputs are in <a href="work/results/">work/results/</a>.</p>
<table><tr><th>model</th><th>tokens / symbols</th><th>best score</th><th>null</th><th>result</th><th>note</th></tr>''' + res_rows + '''</table>

<h2 id="bench">12. Decoder / encoder workbench</h2>
<p>Each glyph class has a letter, and the visualizer and the decoded text update live. The preset is the solved Latin key; “,” is the comma glyph and “?” the unread one. “Frequency order” assigns ETAOIN… by rank, as a reminder of where round 1 started.</p>
<div class="ctl"><button id="kBest">Latin key (solved)</button><button id="kFreq">Frequency order</button><button id="kClear">Clear</button></div>
<div class="keytab" id="keytab"></div>
<h3>Decoded text (current key)</h3>
<div class="out" id="decOut"></div>
<h3>Encoder (current key)</h3>
<p class="small muted">Type Latin (or anything). j is written as i. Letters with no glyph in the key (k, w, y, z) show as “?”.</p>
<textarea id="encIn" rows="2">hoc aliquid forte homo erat</textarea>
<div class="out" id="encTok"></div>
<div class="encgrid" id="encImg"></div>

<h2 id="open">13. Open points</h2>
<ul>
<li><b>Page 2, line 1</b> reads letter by letter <span class="mono">c a o u t ? n v i r n o m i n e s a o l u s e</span>, where ? is the one-off glyph <code>|_</code> and either o may be a p (some p's look like o). A word search over the Tatoeba Latin vocabulary finds <i>caput in vir nomine …</i> (“head / chapter, in man name …”) as the closest fit, but that is not grammatical, and the tail (<i>sa?luse</i>) does not resolve. Context requires a link between “something was born out of nothing” and “no one is certain how, when, what or why it was created”. A word such as “however” or “but” is expected, perhaps preceded by a name or a heading. I leave the line unread.</li>
<li>The glyphs for j, k, w, y and z are unknown, because the text does not use them.</li>
<li>The story stops at the end of page 2. The last two columns are scribbled out, and the writer may have continued on another page.</li>
</ul>

<h2 id="files">14. Files, methods and sources</h2>
<ul>
<li><code>source/</code>: the two photos as downloaded.</li>
<li><code>work/strips.py</code>, <code>work/rot.py</code>, <code>work/p1_lines.json</code>, <code>work/p2_lines.json</code>: turn the photos, fit each stem, and write straightened strips. <code>work/trans_v2.txt</code> is the corrected transcription (glyph@x), <code>work/trans_v1.txt</code> the round-1 one; <code>work/transcription.json</code> is v2 with letters.</li>
<li><code>work/latin_reading.txt</code>: the intended Latin per line. <code>work/align_latin.py</code>: edit-distance alignment of the reading with the glyphs. <code>work/crop_by_letter.py</code>: crops of a class grouped by aligned letter (how the misreadings were checked). <code>work/relabel.py</code>: applies the fixes. <code>work/latinview.py</code>: line strips labelled with letters. <code>work/make_images_v2.py</code>, <code>work/report_key.py</code>: class sheets and the key.</li>
<li><code>work/build_lang_tables.py</code> (+ <code>build_lang_tables_rom.py</code>): Tatoeba and phonetic-English n-gram tables. <code>work/run_langid.py</code>: solver-based language ID with nulls and controls. <code>work/azsolveA.c</code>: the solver (AZdecrypt-style homophonic simulated annealing, alphabets up to 62 letters). Results: <a href="work/results/langid/">work/results/langid/</a> (<code>langid_v1.jsonl</code>, <code>langid_v2.jsonl</code>, both Latin solves, <code>models.json</code>, <code>tatoeba_codes.txt</code>). The tables themselves are not stored (about 30 MB); the scripts rebuild them from the Tatoeba exports.</li>
<li><code>work/hmm_cv.py</code>, <code>work/sukhotin.py</code>, <code>work/syllable_fingerprint.py</code>: vowel/consonant structure. <code>work/stats.py</code>, <code>work/repeats.py</code>, <code>work/rep_profile.py</code>: statistics. Round-1 scripts (<code>work/build_tables.py</code>, <code>work/build_romaji.py</code>, <code>work/plant_noise.py</code>, <code>work/halves.py</code>, <code>work/autosplit.py</code>, <code>work/diac.py</code>, …) and <code>work/build_report_v1.py</code> are kept.</li>
</ul>
<p><b>Sources.</b> Post and comments: <a href="https://www.reddit.com/r/Decoders/comments/1mtwd0u/got_bored_made_an_alphabet_curious_on_how_long_it/">r/Decoders 1mtwd0u</a> (u/Patchwork1999 and the commenters named in §1). Language data: <a href="https://tatoeba.org/">Tatoeba</a> per-language sentence exports (<a href="https://downloads.tatoeba.org/exports/per_language/">downloads.tatoeba.org/exports/per_language</a>, CC BY 2.0 FR); <a href="https://github.com/cmusphinx/cmudict">CMU Pronouncing Dictionary</a>; round 1 also used Jarlve's AZdecrypt n-gram tables, 30 <a href="https://www.gutenberg.org/">Project Gutenberg</a> books and <a href="https://www.aozora.gr.jp/">Aozora Bunko</a> texts. Romanisation: <a href="https://pypi.org/project/Unidecode/">Unidecode</a>, <a href="https://github.com/miurahr/pykakasi">pykakasi</a>, <a href="https://github.com/mozillazg/python-pinyin">pypinyin</a>, <a href="https://github.com/indic-transliteration/indic_transliteration_py">indic_transliteration</a>. Phyrexian script, for comparison: <a href="https://mtg.wiki/page/Phyrexian_language">MTG Wiki, Phyrexian language</a>; <a href="https://sites.google.com/view/phytran/faq">Phytran FAQ</a>; <a href="https://fxbuson.github.io/PhyrexianDictionary/tutorial?chapter=0">fxbuson's Phyrexian Dictionary tutorial</a>. The writer's alphabet shares only the vertical-line layout with it, as the writer said.</p>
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
