"""Build index.html for the "Ignore This" exam page.
Usage: python3.11 -I work/build_report.py   (run from the report folder)"""
import json, html, re, collections

boxes = json.load(open('results/word_boxes.json'))
stats = json.load(open('results/stats.json'))
mono = json.load(open('results/monosub_attempt.json'))
clus = json.load(open('results/repeat_clustering.json'))
page = stats['page']; base = stats['baselines']
E = html.escape

GLYPHS = {  # symbol -> (what it looks like)
    'h': 'tall looped ascender + round hump, like a cursive <i>h</i> (often chained: <code>hhhh</code>)',
    'z': 'z / &#658; shape with a loop or tail',
    'u': 'u-like double hump (minims)',
    'T': '7-like stroke with a long top bar, as in the <i>T</i> of the heading &ldquo;This&rdquo;',
    'o': 'small round <i>o</i>',
    'H': 'crossed double stem, like <i>tt</i>, <i>#</i> or <i>H</i>',
    'N': 'zig-zag <i>N</i> (cursive capital N / R look-alike)',
    'n': 'single hump, like <i>n</i>',
    '2': 'small word-initial <i>2</i> / <i>a</i>-like sign (<code>2Nz</code>, <code>2Hn</code>)',
    'R': '<i>R</i> / <i>N</i> with a loop on top (<code>huRen</code>)',
    'e': 'small <i>e</i> loop',
    'a': '<i>a</i>',
    'x': '<i>x</i> / small cross',
    'L': 'tall loop-topped <i>L</i> / <i>Z</i>, word-initial',
    'J': '<i>J</i> / <i>y</i> with a descender hook',
    's': '<i>s</i>', 'k': '<i>k</i>', 'l': 'single tall stroke, <i>l</i> / <i>i</i>', 'c': '<i>c</i>',
    'i': '<i>i</i> with a mark above', 't': 'lower-case <i>t</i>', '7': 'small raised <i>7</i> (in <code>n7</code>)',
    'B': '<i>B</i>-like (once)', 'v': '<i>v</i>', 'y': '<i>y</i>', 'r': '<i>r</i>',
}
ENG_ORDER = 'etaoinshrdlcumwfgypbvkjxqz'

sym = page['symbol_freq']; nlet = page['letters']
key_rows = []
for r, (s, c) in enumerate(sym):
    key_rows.append(f"<tr><td class='num'>{r+1}</td><td class='mono big2'>{E(s)}</td><td>{GLYPHS.get(s, '')}</td>"
                    f"<td class='num'>{c}</td><td class='num'>{100*c/nlet:.1f}%</td><td class='mono'>{ENG_ORDER[r] if r < 26 else ''}</td></tr>")
key_table = '\n'.join(key_rows)

# letter -> symbol direction is meaningless for gibberish; give the symbol -> words index instead
toks = [(L['line'], j+1, t.strip('.,-')) for L in boxes for j, t in enumerate(L['tokens'])]
by_sym = collections.defaultdict(set)
for _, _, t in toks:
    for ch in set(t):
        if t != '[X]': by_sym[ch].add(t)
idx_rows = '\n'.join(f"<tr><td class='mono big2'>{E(s)}</td><td class='num'>{len(by_sym[s])}</td><td class='mono small'>{E(' '.join(sorted(by_sym[s])[:14]))}{' &hellip;' if len(by_sym[s]) > 14 else ''}</td></tr>" for s, _ in sym)

wf = page['word_freq']
wf_rows = '\n'.join(f"<tr><td class='mono'>{E(w)}</td><td class='num'>{c}</td><td class='num'>{100*c/stats['n_tokens']:.1f}%</td></tr>" for w, c in wf if c >= 2)

def rng(lang, k, fmt='{:.3f}'):
    b = base[lang][k]
    return f"{fmt.format(b['mean'])} <span class='small'>({fmt.format(b['min'])}&ndash;{fmt.format(b['max'])})</span>"
METRICS = [
    ('top_symbol_share', 'Share of the commonest sign', '{:.3f}', True),
    ('IC', 'Index of coincidence', '{:.3f}', True),
    ('runs_ge3_per_1000', 'Runs of 3+ identical signs per 1000 signs', '{:.2f}', True),
    ('max_run', 'Longest run of one sign', '{:.0f}', True),
    ('words_with_run_ge3', 'Words containing such a run', '{:.0f}', True),
    ('distinct_symbols', 'Distinct signs', '{:.0f}', False),
    ('mean_word_len', 'Mean word length', '{:.2f}', False),
    ('types', 'Different words (of 237)', '{:.0f}', False),
    ('hapax', 'Words used once', '{:.0f}', False),
    ('top_word_share', 'Share of the commonest word', '{:.3f}', False),
    ('top5_word_share', 'Share of the 5 commonest words', '{:.3f}', False),
    ('one_symbol_words_share', 'Share of one-sign words', '{:.3f}', False),
]
stat_rows = []
for k, label, fmt, bad in METRICS:
    v = page[k]
    out = any(v > base[l][k]['max'] for l in base) and all(v > base[l][k]['max'] for l in base)
    cls = ' class="hl"' if (bad and out) else ''
    stat_rows.append(f"<tr{cls}><td>{label}</td><td class='num'><b>{fmt.format(v)}</b></td>" +
                     ''.join(f"<td class='num'>{rng(l, k, fmt)}</td>" for l in base) + '</tr>')
stat_table = '\n'.join(stat_rows)

mono_rows = []
for lang in ('English', 'German', 'Polish'):
    for name, v in mono[lang].items():
        mono_rows.append(f"<tr><td>{lang}</td><td>{ {'all glyphs': 'all signs', 'h = null': 'every h a null'}.get(name, name) }</td><td class='num'>{v['len']}</td><td class='num'><b>{v['best_per_letter']:.2f}</b></td>"
                         f"<td class='num'>{v['shuffled_glyphs_per_letter']:.2f}</td><td class='num'>{v['real_text_per_letter']:.2f}</td></tr>")
mono_table = '\n'.join(mono_rows)
san = mono['sanity']

trans_lines = [l.rstrip('\n') for l in open('results/transcription.txt', encoding='utf-8') if l.strip() and not l.startswith('#')]
trans_pre = '\n'.join(f"{i+1:2d}  {E(l)}" for i, l in enumerate(trans_lines))

chart = {'labels': [f'#{i+1}' for i in range(8)],
         'series': [{'name': 'Exam page', 'v': page['rank_profile']}] +
                   [{'name': f'{l} (mean)', 'v': base[l]['rank_profile']} for l in base]}

DATA = {'boxes': boxes, 'W': 1080, 'H': 1440, 'chart': chart,
        'base': {l: {k: base[l][k] for k in ('top_symbol_share', 'IC', 'runs_ge3_per_1000', 'max_run')} for l in base}}

pg = page
h_share = 100 * pg['top_symbol_share']
eng_max = 100 * base['English']['top_symbol_share']['max']
ger_max = 100 * base['German']['top_symbol_share']['max']

HTML = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>&ldquo;Ignore This&rdquo;: the blank exam with a page of strange handwriting (r/whatisit 1lp0esy, r/Cipher 1lp3kd2), explained as pseudo-writing</title>
<style>
:root{{--bg:#fafaf8;--fg:#1d1d1b;--muted:#666662;--line:#dcdcd4;--card:#fff;--accent:#0b6e4f;--accent-bg:#e3f3ec;--warn:#a4400f;--warn-bg:#fbeadf;--hl:#e0452b;--same:#ffd84a;
--s1:#257de0;--s2:#f47230;--s3:#00b894;--s4:#f2a600;
--mono:Menlo,Consolas,"DejaVu Sans Mono",ui-monospace,monospace}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:32px 20px 80px}}
h1{{font-size:1.6rem;margin:0 0 4px;line-height:1.25}}
h2{{font-size:1.2rem;margin:44px 0 8px;padding-top:10px;border-top:1px solid var(--line)}}
h3{{font-size:1rem;margin:22px 0 6px}}
p{{margin:8px 0}}.sub{{color:var(--muted);margin-bottom:18px}}
code,.mono{{font-family:var(--mono);font-size:.9em}}
a{{color:var(--accent)}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:12px 0}}
.status{{background:var(--accent-bg);border-color:var(--accent)}}
.status .big{{font-size:1.15rem;font-weight:600;line-height:1.5}}
.label{{font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}}
table{{border-collapse:collapse;font-size:.9rem}}
th,td{{border-bottom:1px solid var(--line);padding:4px 10px;text-align:left;vertical-align:middle}}
th{{color:var(--muted);font-weight:600}}
td.num,th.num{{text-align:right;font-variant-numeric:tabular-nums;font-family:var(--mono);white-space:nowrap}}
tr.hl td{{background:#fff3c4}}
ul,ol{{margin:6px 0 6px 22px;padding:0}}li{{margin:4px 0}}
.small{{font-size:.86rem;color:var(--muted)}}
details{{margin:8px 0}}summary{{cursor:pointer;color:var(--muted);font-size:.92rem}}
blockquote{{margin:10px 0;padding:6px 14px;border-left:3px solid var(--line);background:var(--card)}}
.btn{{font:inherit;font-size:.88rem;padding:4px 12px;border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:6px;cursor:pointer}}
.btn:hover{{border-color:var(--accent)}}.btn.on{{border-color:var(--accent);background:var(--accent-bg)}}
.row{{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:8px 0}}
textarea,input[type=text],input[type=number]{{font-family:var(--mono);font-size:.9rem;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:6px 8px}}
textarea{{width:100%;min-height:90px;resize:vertical}}
nav.toc{{font-size:.92rem;columns:2;column-gap:30px}}nav.toc a{{display:block;padding:1px 0}}
pre{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px;overflow-x:auto;font-family:var(--mono);font-size:.9rem;line-height:1.5}}
.big2{{font-size:1.15rem}}
.fig{{max-width:100%;border:1px solid var(--line);border-radius:6px;background:#fff}}
.cap{{font-size:.86rem;color:var(--muted);margin:2px 0 14px}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}@media(max-width:800px){{.two{{grid-template-columns:1fr}}}}
/* overlay */
#ov{{position:relative;max-width:900px;margin:8px 0;border:1px solid var(--line);border-radius:6px;overflow:hidden;background:#fff}}
#ov img{{display:block;width:100%;height:auto}}
.bx{{position:absolute;border:1.5px solid transparent;border-radius:3px;cursor:pointer}}
.bx:hover{{border-color:var(--hl)}}
.bx.same{{border-color:var(--hl);background:rgba(255,216,74,.38)}}
.bx.chain{{border-color:#c0392b;background:rgba(224,69,43,.18)}}
.bx.c0{{background:rgba(37,125,224,.28);border-color:var(--s1)}}.bx.c1{{background:rgba(244,114,48,.28);border-color:var(--s2)}}
.bx.c2{{background:rgba(0,184,148,.28);border-color:var(--s3)}}.bx.c3{{background:rgba(242,166,0,.30);border-color:var(--s4)}}
.bx .lb{{display:none;position:absolute;left:50%;top:100%;transform:translateX(-50%);font:11px var(--mono);line-height:1;color:#1a3fbf;background:rgba(255,255,255,.88);padding:1px 2px;border-radius:2px;white-space:nowrap;pointer-events:none}}
#ov.labels .bx .lb{{display:block}}
#ovinfo{{min-height:1.6em;font-size:.95rem}}
.sw{{display:inline-block;width:12px;height:12px;border-radius:3px;vertical-align:-1px;margin-right:4px}}
/* chart */
#chart{{position:relative}}#tip{{position:absolute;pointer-events:none;background:#fff;border:1px solid var(--line);border-radius:6px;padding:4px 8px;font-size:.85rem;box-shadow:0 2px 8px rgba(0,0,0,.08);display:none;white-space:nowrap}}
.legend span{{margin-right:14px;font-size:.88rem}}
.gen{{font-family:var(--mono);white-space:pre-wrap;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px;min-height:60px}}
.verdict-ok{{color:var(--accent);font-weight:600}}.verdict-bad{{color:var(--warn);font-weight:600}}
</style></head><body><main>

<h1>&ldquo;Ignore This&rdquo;: a blank exam with a page of strange handwriting</h1>
<p class="sub">A lecturer found this page in an otherwise empty problem set and posted it to r/whatisit as
<a href="https://www.reddit.com/r/whatisit/comments/1lp0esy/student_didnt_answer_any_questions_on_the_exam/">&ldquo;Student didn't answer any questions on the exam, but wrote this down and submitted it&rdquo;</a>
(<a href="https://www.reddit.com/user/poppycocktbbt">u/poppycocktbbt</a>, 1&nbsp;July&nbsp;2025, 12:30&nbsp;UTC).
Two hours later it was reposted to r/Cipher as
<a href="https://www.reddit.com/r/Cipher/comments/1lp3kd2/this_post_appeared_in_my_front_page_can_anyone/">&ldquo;This post appeared in my front page. Can anyone crack this? Or is it just gibberish?&rdquo;</a>
(<a href="https://www.reddit.com/user/Feop1">u/Feop1</a>, 14:47&nbsp;UTC). Analysed 2026-12-26.</p>

<div class="card status">
<div class="label">Verdict: NOT A CIPHER (explained)</div>
<div class="big">The page is pseudo-writing: invented, cursive-looking &ldquo;words&rdquo; written to fill the exam time. It does not encode English, German, Polish, Russian or any other language, and there is nothing to decipher.</div>
<ul style="margin-top:10px">
<li><b>One sign makes up {h_share:.0f}% of the text.</b> It is a looped stroke that looks like a cursive <i>h</i>, and it is often written 4, 5 or 6 times in a row
(<code>LhhThhhh</code>, <code>Lhuchhhhh</code>, <code>zxuhHNhhhhh</code>). No alphabet does that. In 300 random passages of the same length, the commonest letter never passed {eng_max:.1f}% in English or {ger_max:.1f}% in German.
Runs of 3 or more identical letters were almost absent from real text (a few per 100,000 letters). Here there are 18 per 1,000 signs, and 20 of the 237 words have one (<a href="#chains">&sect;5</a>, <a href="#stats">&sect;6</a>).</li>
<li><b>The &ldquo;words&rdquo; are stock shapes.</b> <code>2Nz</code> is written 18 times, and <code>oTH</code> and <code>huRen</code> 9 times each. The copies are almost identical (<a href="#stock">&sect;7</a>), which is why many readers felt it had to be a real script.
But at the word level the page only copies how language <i>looks</i>: a few short words repeat and most long words are unique. At the letter level it fails every test.</li>
<li><b>A substitution solver gets nowhere.</b> As a one-to-one letter code, the page scores far below real English, German or Polish, and only a little above the same signs shuffled at random. The same solver breaks a real English code of the same length 100% of the time (<a href="#attack">&sect;8</a>).</li>
<li><b>The context fits time-filling.</b> The writer headed the page &ldquo;Ignore This&rdquo; in ordinary handwriting, left every question blank and wrote no name. The most-upvoted reply (u/InternationalAnimal, 598 points) and u/Schwimbus on r/Cipher gave the same reading: the student pretended to write so they would not stand out by sitting idle or leaving early (<a href="#meaning">&sect;10</a>).</li>
</ul>
</div>

<h2 id="toc">Contents</h2>
<nav class="toc">
<a href="#source">1. Source and citations</a>
<a href="#page">2. The page, with an interactive overlay</a>
<a href="#transcription">3. Transcription</a>
<a href="#key">4. Full sign table (sign &rarr; look-alike, counts)</a>
<a href="#chains">5. Evidence 1: chains of the looped sign</a>
<a href="#stats">6. Evidence 2: statistics against real languages</a>
<a href="#stock">7. Evidence 3: why it still looks like a script</a>
<a href="#attack">8. Substitution attack (English, German, Polish)</a>
<a href="#scripts">9. Scripts people proposed: Cyrillic, S&uuml;tterlin, shorthand</a>
<a href="#meaning">10. What the page most likely is</a>
<a href="#tools">11. Tools: pseudo-writing generator and text tester</a>
<a href="#ai">12. The &ldquo;translations&rdquo; in the threads</a>
<a href="#open">13. Open questions</a>
<a href="#credits">14. Sources and credits</a>
<a href="#files">15. Files</a>
</nav>

<h2 id="source">1. Source and citations</h2>
<ul>
<li><b>Original post:</b> r/whatisit <code>1lp0esy</code> by <a href="https://www.reddit.com/user/poppycocktbbt">u/poppycocktbbt</a>, 2025-07-01 12:30:37 UTC, flair &ldquo;New, what is it?&rdquo;. Text:
<blockquote>Grading some problem sets and came across this masterpiece&hellip; I&rsquo;m genuinely trying to decode what this means if it means anything. Modern art? Trying to summon a math demon? Cry for help? Just gibberish? The problem set was entirely empty except for this one paper. Genuinely curious. What are your thoughts? Am I cursed now?</blockquote>
In a comment OP added: <i>&ldquo;EDIT: this happened at Uni, so I don't know who submitted it and the person is probably in their mid 20s&rdquo;</i>. Asked why the paper had no name, OP replied: <i>&ldquo;as the student didn't answer any questions on the paper, they didn't write down a name either&rdquo;</i>.
By 13:47 UTC the post had 686 points and 307 comments; the archive holds 1,147 comments in all. Later that day the post was deleted (commenters asked &ldquo;why'd they delete it?&rdquo;), and the image <code>i.redd.it/hujy8sy7b9af1.jpeg</code> now returns 404.</li>
<li><b>Repost:</b> r/Cipher <code>1lp3kd2</code> by <a href="https://www.reddit.com/user/Feop1">u/Feop1</a>, 2025-07-01 14:47 UTC. It is a gallery of two images: a phone screenshot of the r/whatisit post and the photo itself at 720&times;960 px. The r/Cipher thread has 8 comments; see <a href="#credits">&sect;14</a>.</li>
<li><b>Image used here:</b> the 1080&times;1440 px Reddit preview of the original photo, recovered from the Wayback Machine capture of
<code>preview.redd.it/&hellip;-v0-hujy8sy7b9af1.jpeg?width=1080</code> (2025-07-01 13:08 UTC). It is sharper than the 720 px copy in the r/Cipher gallery.</li>
<li><b>Comments:</b> read from the user's saved r/Cipher page, from the Wayback Machine snapshot of the r/whatisit thread (2025-07-01 13:47 UTC, about 200 comments), and from the <a href="https://pullpush.io/">PullPush</a> Reddit archive (all 1,147 comments of the r/whatisit thread, 2025-07-01 to 07-16; all were scanned for identifications, and OP's four comments are quoted here).</li>
</ul>

<h2 id="page">2. The page, with an interactive overlay</h2>
<p>Each box is one &ldquo;word&rdquo; (word boxes were found automatically from the gaps in the ink, then corrected by hand on lines 4, 5, 21, 26 and 28). Hover a box to see its transliteration. Click a box to light up every copy of the same word.</p>
<div class="row">
<button class="btn" id="bLab">show transliteration</button>
<button class="btn" id="bChain">words with 3+ identical signs in a row</button>
<button class="btn" id="bStock">the 4 commonest words</button>
<button class="btn" id="bClr">clear</button>
<span id="stockLeg" class="small" style="display:none"><span class="sw" style="background:var(--s1)"></span>2Nz <span class="sw" style="background:var(--s2)"></span>oTH <span class="sw" style="background:var(--s3)"></span>huRen <span class="sw" style="background:var(--s4)"></span>hH</span>
</div>
<div id="ovinfo" class="small">&nbsp;</div>
<div id="ov"><img src="img/page_1080.jpg" alt="Photo of a sheet of exam paper headed 'Ignore This' in normal handwriting, followed by 28 lines of looping cursive-like pseudo-writing; one word near the end is blacked out."></div>
<p class="cap">Photo: u/poppycocktbbt via Reddit (1080 px preview, Wayback Machine). The blacked-out word is on the last line.</p>

<h2 id="transcription">3. Transcription</h2>
<p>The signs are not letters of a known script, so they are labelled by the Latin letter each one looks most like (the labels are explained in <a href="#key">&sect;4</a>). This is a look-alike labelling, not a reading. At this resolution some calls are uncertain (<code>u</code>/<code>n</code>, <code>z</code>/<code>2</code>, <code>N</code>/<code>R</code>, how many loops a long chain has). None of the conclusions depends on those calls (<a href="#open">&sect;13</a>).</p>
<pre>{trans_pre}</pre>
<p class="small">28 lines, 237 words, 1106 signs, 26 distinct labels. <code>[X]</code> = the blacked-out word. Plain text: <a href="results/transcription.txt">results/transcription.txt</a>; word boxes: <a href="results/word_boxes.json">results/word_boxes.json</a>.</p>

<h2 id="key">4. Full sign table</h2>
<p>Every sign label, with what it looks like and how often it occurs. The last column shows which English letter has the same frequency rank, as a reminder of what a substitution cipher of English would need: the page's top sign would have to stand for <i>e</i>, at more than twice <i>e</i>'s real share.</p>
<div class="two"><div>
<table><thead><tr><th class="num">rank</th><th>sign</th><th>looks like</th><th class="num">count</th><th class="num">share</th><th>English letter at that rank</th></tr></thead>
<tbody>{key_table}</tbody></table>
</div><div>
<h3 style="margin-top:0">Sign &rarr; words that contain it</h3>
<table><thead><tr><th>sign</th><th class="num">words</th><th>examples</th></tr></thead><tbody>{idx_rows}</tbody></table>
<h3>Words written more than once</h3>
<table><thead><tr><th>word</th><th class="num">count</th><th class="num">share of 237</th></tr></thead><tbody>{wf_rows}</tbody></table>
</div></div>

<h2 id="chains">5. Evidence 1: chains of the looped sign</h2>
<p>The commonest sign is a tall loop followed by a round hump. It is written in unbroken chains, mostly at the ends of words, and the loops in a chain are the same shape and size. In an alphabet, a chain like this would mean the same letter 4 to 7 times in a row. That does not happen in English, German, Polish or Russian. It is, however, what a hand produces when it imitates joined-up writing without writing anything: the loop-and-hump stroke is the easiest way to keep the pen moving.
u/Orb-of-Muck made this argument in the r/whatisit thread (&ldquo;some words with up to four &lsquo;h&rsquo;s in a row, so I would discard the cypher theory and go for gibberish written as to not look idle&rdquo;), and u/TheDixonCider420420 and u/bonefawn also noticed the &ldquo;hhh&rdquo; chains.</p>
<img class="fig" src="img/h_chains.png" alt="Five words cut from the page, enlarged three times, each ending in a chain of four to seven identical loop-and-hump strokes." style="max-width:760px">
<p class="cap">Five of the 20 words with a run of 3 or more identical signs, cut from the 1080 px photo and enlarged three times.</p>

<h2 id="stats">6. Evidence 2: statistics against real languages</h2>
<p>For each language, 300 random 237-word passages were taken from Project Gutenberg books (English: <i>Pride and Prejudice</i>, <i>Moby-Dick</i>, <i>Sherlock Holmes</i>, <i>Frankenstein</i>, <i>A Tale of Two Cities</i>, <i>Dracula</i>; German: <i>Die Verwandlung</i>, <i>Faust I</i>, <i>Effi Briest</i>; Polish: <i>Pan Tadeusz</i>, <i>Sonety</i>). The same measures were computed on each passage and on the page. Cells show the mean and, in brackets, the lowest and highest of the 300 passages. Highlighted rows are where the page lies outside the range of every language.</p>
<table><thead><tr><th>measure</th><th class="num">exam page</th>{''.join(f'<th class="num">{l}</th>' for l in base)}</tr></thead><tbody>{stat_table}</tbody></table>
<p>The pattern is clear. Every letter-level measure (top sign share, index of coincidence, runs) is far outside the range of the real languages. Every word-level measure (word length, vocabulary size, how often the top words repeat) is ordinary. A writer copying the look of writing controls word shapes and spacing, which can be seen. They don't control letter statistics, which cannot.</p>
<h3>How much of the text the commonest signs take up</h3>
<div class="legend" id="leg"></div>
<div id="chart"><div id="tip"></div></div>
<p class="cap">Share of all signs taken by the commonest sign (#1), the second commonest (#2), and so on. The page's #1 sign towers over the top letter of every language. Exact values are in <a href="results/stats.json">results/stats.json</a>.</p>

<h2 id="stock">7. Evidence 3: why it still looks like a script</h2>
<p>Many commenters argued that the page must mean something, because the same &ldquo;words&rdquo; recur with the same strokes (u/mayor1010: &ldquo;This looks like a well-practiced writing system&rdquo;; u/yumeryuu: &ldquo;This has to be a cipher&rdquo;; u/Tall-Concern8603: &ldquo;its insane the sheer accuracy that some letters repeat looking exactly the same&rdquo;). The repetition is real. Here are all copies of the three commonest words:</p>
<p class="small"><b>2Nz</b> (18 copies)</p><img class="fig" src="img/word_2Nz.png" alt="Eighteen copies of the commonest word, shaped like '2NZ', cut from the page; all nearly identical.">
<p class="small"><b>oTH</b> (9 copies) and <b>huRen</b> (9 copies)</p>
<div class="two"><img class="fig" src="img/word_oTH.png" alt="Nine copies of the word 'oTH'."><img class="fig" src="img/word_huRen.png" alt="Nine copies of the word 'huRen'."></div>
<p>Exact repetition does not show meaning. u/barnowl1980 answered it in the thread: &ldquo;It's easy to repeat short gibberish words and the same pen strokes just mean the same handwriting.&rdquo; Someone who scribbles for an hour settles into a few comfortable shapes and falls back on them between the long improvised ones. In this text the repeats are the short words (<code>2Nz</code>, <code>oTH</code>, <code>hH</code>, <code>2Hn</code>, <code>Tho</code>). 132 of the 161 different words occur only once, and nearly all the long ones are unique, typically a distinctive first sign followed by a run of loops. Repeated short words are what makes the page look like a language at a glance. The letter statistics show it is not one.</p>
<p>u/GabenIsReal, who said frequency analysis was his speciality in military work, made two points. Patterns like <i>a-b-aaa</i> mean &ldquo;total lack of linguistic integrity&rdquo;. And &ldquo;most duplicates I see are clustered closely between 2-3 line spacings, indicating a pattern that was reused due to proximity of having just written it&rdquo;. The second point can be measured. Successive copies of the same word on the page are on average <b>{clus['page_mean_gap']:.1f}</b> words apart. If the same 237 words are shuffled at random, the average gap is {clus['shuffled_mean']:.1f} &plusmn; {clus['shuffled_sd']:.1f}, and only {round(clus['p']*20000)} of 20,000 shuffles bunch repeats as tightly as the page (p&nbsp;&asymp;&nbsp;{clus['p']:.5f}). In 300 passages of <i>Pride and Prejudice</i> of the same length, the median ratio of real to shuffled gap is {clus['english_median_ratio']:.2f}, against {clus['page_ratio']:.2f} for the page, and only {100*clus['english_share_p_lt_0.01']:.0f}% of the passages reach p&nbsp;&lt;&nbsp;0.01. So the writer re-used the shapes they had just written, which fits a hand on autopilot (<a href="results/repeat_clustering.json">results/repeat_clustering.json</a>).</p>
<p>Two details are often cited as proof of meaning: the blacked-out word on the last line, and the end <code>2Nz 2Nz thh</code>. Neither carries information. Crossing a word out costs a writer nothing, whatever their reason. A doubled function word straight after it would be odd in English, German or Polish, but it is natural for someone filling the line with stock shapes.</p>

<h2 id="attack">8. Substitution attack (English, German, Polish)</h2>
<p>As a serious test, the 1106 signs were treated as a one-to-one letter code (26 labels to 26 letters) and attacked with simulated annealing on quadgram statistics, with 12 restarts per run. Commenters had suggested German and Polish, so those were tried as well as English. A second variant drops every <code>h</code> as a null. Scores are average log<sub>10</sub> quadgram probability per letter (higher is better).</p>
<table><thead><tr><th>language</th><th>variant</th><th class="num">signs</th><th class="num">best key found</th><th class="num">control: signs shuffled</th><th class="num">real text, same length</th></tr></thead><tbody>{mono_table}</tbody></table>
<p>The best keys sit about 1.5 points per letter below real text (a factor of about 30 per letter) and only 0.3 above the control, which is the same signs in random order. They decrypt to letter soup. The solver itself works: on a real English monoalphabetic cipher of the same length it recovered {san[0]['letters_recovered']*100:.0f}% of the letters (score {san[0]['solved_per_letter']:.2f}), and {san[1]['letters_recovered']*100:.0f}% at 805 letters. Keys and decryptions are in <a href="results/monosub_attempt.json">results/monosub_attempt.json</a>.</p>
<p>A homophonic or syllabic system cannot rescue the idea either. The long runs would then be several <i>different</i> letters drawn identically, and those could not be told apart even by the writer.</p>

<h2 id="scripts">9. Scripts people proposed</h2>
<h3>Cursive Cyrillic (Russian, Ukrainian, Bulgarian)</h3>
<p>This was the commonest guess (u/sometimes-no on r/Cipher; u/Avayeon, u/GhostGirl32, u/Single_Rabbit_9575, u/Copropositor, u/READ-THIS-LOUD, u/Drea937, u/grilledfuzz, u/TG1970, u/Mental-Ask8077 on r/whatisit). Some signs do resemble handwritten <i>и</i>, <i>т</i>, <i>л</i>, <i>я</i>. But u/Avayeon tried mapping the signs to Cyrillic and got only gibberish, and u/Copropositor could &ldquo;recognize some letters but no words&rdquo;. Russian also has no letter near 27%, almost never triples a letter, and is full of one-letter words (<i>и</i>, <i>в</i>, <i>с</i>, <i>я</i>, <i>а</i>). The page has no one-letter words at all. OP, who can write Russian cursive, said so twice: &ldquo;I do, it's not russian&rdquo; and &ldquo;that's definitely not it&rdquo;. u/Emergency_Problem101: &ldquo;This does not look like Ukranian or Russian, even tho the visual similarities do exist. I do not think it's of any natural language&rdquo;. u/Beneficial_Alps_1338 agreed (&ldquo;Definitely not Ukrainian, nor russian&rdquo;), and so did u/Myamymyself on r/Cipher (&ldquo;It's not Cyrillic&rdquo;).</p>
<h3>German Kurrent / S&uuml;tterlin</h3>
<p>u/Lootylooty linked the <a href="https://en.wikipedia.org/wiki/S%C3%BCtterlin">S&uuml;tterlin</a> article on r/Cipher. u/Myamymyself thought some letter forms suggested &ldquo;a polish/german speaker&rdquo;, and u/RockyCasino and u/jerbaws asked about German. In r/whatisit, u/Helpful_Suggestion76 claimed it was S&uuml;tterlin and gave a long &ldquo;transcription&rdquo; from Schiller's <i>Don Carlos</i>, which does not fit the page. u/_Z_y_x_w (&ldquo;I speak German and can read S&uuml;tterlin and this looks like nonsense&rdquo;) rejected two such readings: &ldquo;Not even close &hellip; none of the words start with the correct letters in S&uuml;tterlin&rdquo;. u/visveritatis (&ldquo;It's not Kurrent script, nor German&rdquo;), u/philosophywolfe (&ldquo;It's gibberish, but at first glance I thought it was S&uuml;tterlin&rdquo;) and u/__Josh_ (&ldquo;Nope, no German in this text&rdquo;) agreed.
The shapes do not match either. S&uuml;tterlin is built from sharp zig-zags: <i>e</i>, <i>n</i>, <i>m</i>, <i>u</i> and <i>r</i> are pointed minims, and <i>h</i>, <i>f</i>, <i>&#383;</i> and <i>z</i> have loops below the line. The page is rounded Latin-style cursive with almost no descenders.</p>
<img class="fig" src="img/suetterlin_sample_commons.png" alt="A paragraph of German text written in Sütterlin script: sharp zig-zag strokes with long loops above and below the line." style="max-width:360px">
<p class="cap">S&uuml;tterlin sample for comparison: <a href="https://commons.wikimedia.org/wiki/File:S%C3%BCtterlinschrift.png">File:S&uuml;tterlinschrift.png</a>, Wikimedia Commons, CC BY-SA 3.0.</p>
<h3>Shorthand / stenography</h3>
<p>Suggested by u/Radamat (r/Cipher) and u/Symbroson (r/whatisit). u/banjolebb answered: &ldquo;The whole point of shorthand is to make words shorter, and this doesn't seem to do that.&rdquo; The page has 4.7 signs per word, like ordinary longhand. Shorthand systems (Gregg, Pitman, Gabelsberger) use geometric strokes, not loops chained four to six times.</p>
<h3>An invented language or script (Klingon, Tolkien, a private alphabet)</h3>
<p>Raised by u/irmike1283, u/ketsueki82, u/Strange-Damage901, u/conspicuousmatchcut and u/thedudepood; u/Seathing suggested r/neography. A private alphabet for a real language is ruled out by &sect;5&ndash;&sect;8. Any language spelled one sign per sound fails the same tests. A private <i>invented</i> language with no fixed spelling would amount to glossolalia on paper: language-like sounds without meaning. u/NousSommesSiamese's &ldquo;automatic writing&rdquo; and u/CraftFamiliar5243's &ldquo;speaking in tongues in longhand&rdquo; describe it well.</p>

<h2 id="meaning">10. What the page most likely is</h2>
<p>The page is what artists call <i>asemic writing</i>: writing-like marks with no meaning (u/repurposer and u/michaelrshaver suggested the term). The writer could write normally: the heading <i>Ignore This</i> is in ordinary print. They chose to fill the sheet with fake cursive, flagged it as not to be read, and handed it in without a name. The top reply on r/whatisit, from u/InternationalAnimal (598 points), read it this way: &ldquo;they felt embarrassed they couldn't answer any questions and didn't want anyone to know so pretended to be writing until the test was over &hellip; I have definitely done it before&rdquo;. u/Schwimbus summed up the original thread the same way on r/Cipher, and many replies told similar stories of their own (u/Medical-Lie-7416: &ldquo;I would make vague word-like scribbles&rdquo;).
Several commenters (u/barnowl1980, u/Moopies, u/LawnGnomeFlamingo) also urged the lecturer to check in on the student. Nothing in the writing itself says why they did it, and this report does not guess.</p>

<h2 id="tools">11. Tools</h2>
<h3>Pseudo-writing generator</h3>
<p>This generator writes new text in the same style. About 44% of the time it reuses one of the page's repeated words, weighted by how often the page uses it. Otherwise it builds a new word from a second-order Markov chain of the page's signs. Two rules, no meaning, and the output has the same &ldquo;script-like&rdquo; look and the same impossible letter statistics.</p>
<div class="row"><label>lines <input type="number" id="gN" value="6" min="1" max="40" style="width:70px"></label><button class="btn" id="gGo">generate</button><button class="btn" id="gTest">send to tester</button></div>
<div class="gen" id="gOut"></div>
<h3>Text tester</h3>
<p>Paste any text: a transliteration, a suspected cipher, or a passage of real prose. The tester compares its letter statistics with the ranges of the 300 real passages in &sect;6. It is preloaded with the page's transliteration.</p>
<textarea id="tIn"></textarea>
<div class="row"><button class="btn" id="tGo">test</button><button class="btn" id="tPage">load the exam page</button><button class="btn" id="tEng">load an English sample</button></div>
<div id="tOut"></div>

<h2 id="ai">12. The &ldquo;translations&rdquo; in the threads</h2>
<p>More than a dozen people pasted the photo into a chatbot (ChatGPT, Gemini, Perplexity) and posted the answer. When the bot was asked to <i>translate</i>, it invented a text. Every invented text is different:</p>
<ul>
<li><b>German in S&uuml;tterlin/Kurrent:</b> a paper on the DDR school system (u/PizzaMaster8, via ChatGPT); a shopping scene with bread from a DDR factory (u/Abject-Ad-4040); &ldquo;Sarah was standing in the small kitchen&hellip;&rdquo; (u/Longjumping-Ad3493, &ldquo;through IA&rdquo;); a Marquis de Posa monologue from Schiller's <i>Don Carlos</i> (u/Helpful_Suggestion76); a student's writer's block (u/themkaufman); a full &ldquo;flowing transcription&rdquo; (u/Dapper_Tonight_7461); &ldquo;Danach gab ich ihr die Adresse meines Gro&szlig;vaters&hellip;&rdquo; (u/jerbaws). u/_Z_y_x_w rejected these.</li>
<li><b>English:</b> &ldquo;Beyond the old allowance, the holder of the sandals went north&hellip;&rdquo; (u/duxking45, ChatGPT); &ldquo;Back off the 47 minutes which started my note&hellip;&rdquo; (u/ollybolton, ChatGPT); a poem, &ldquo;The Bridge Beneath the Storm&rdquo; (u/Old-Requirement-7821); a 35-line first-person poem about anger and silence (u/GodricTheNorthman); cipher &ldquo;decodings&rdquo; (u/irmike1283 and u/One-Stress-6734, ChatGPT); a short story (u/Mundane_Ability_1408).</li>
<li><b>Other:</b> a Cyrillic &ldquo;transcription&rdquo; (u/FolleOrdinario, GPT); the Standard Galactic Alphabet from Commander Keen (u/Dr_Eric, Gemini).</li>
<li><b>The bots that were asked whether it is readable</b> said no: u/Dr_Dapertutto (&ldquo;intentional gibberish&rdquo;), u/me-noob (&ldquo;fake or simulated cursive&rdquo;), u/hattybin, u/Double_Audience6911 and u/Kitchen-Elk3523 (ChatGPT: &ldquo;intentionally obfuscated or nonsensical&rdquo;, &ldquo;not actually readable or meaningful&rdquo;), u/mrcfrs (ChatGPT: &ldquo;fake cursive gibberish to appear busy&rdquo;), u/Shadowfalx (Perplexity: &ldquo;no discernible pattern that corresponds to any actual alphabet, code, or linguistic system&rdquo;).</li>
</ul>
<p>No two of the translations agree on even the first line, and none gives a sign-to-letter key that could be checked against the page. u/snaphat said it in the thread: &ldquo;There's multiple people posting completely different inconsistent responses from it on this thread.&rdquo;</p>

<h2 id="open">13. Open questions</h2>
<ul>
<li><b>The transcription is a look-alike labelling from a 1080 px photo.</b> Different calls on similar signs (<code>u</code>/<code>n</code>, <code>2</code>/<code>z</code>, <code>N</code>/<code>R</code>) would change the minor counts. They would not change the main findings: the chains of 4&ndash;7 identical loop-and-hump strokes are plain in the enlargements (&sect;5), and one sign class covering over a quarter of the text does not depend on the fine distinctions.</li>
<li><b>The blacked-out word</b> cannot be recovered from the photo. Nothing about it suggests it was a real word, but nothing rules that out either (u/Nordicat: &ldquo;I feel like they accidentally wrote a legible word there&rdquo;).</li>
<li><b>Only the student knows for sure.</b> OP did not know who wrote it, and the post was deleted the same day without an update.</li>
</ul>

<h2 id="credits">14. Sources and credits</h2>
<ul>
<li><a href="https://www.reddit.com/user/poppycocktbbt">u/poppycocktbbt</a> (OP; also ruled out Russian cursive), original r/whatisit post and photo: <a href="https://www.reddit.com/r/whatisit/comments/1lp0esy/student_didnt_answer_any_questions_on_the_exam/">reddit.com/r/whatisit/comments/1lp0esy</a> (deleted; Wayback captures <a href="https://web.archive.org/web/20250701134728/https://www.reddit.com/r/whatisit/comments/1lp0esy/student_didnt_answer_any_questions_on_the_exam/">13:47 UTC</a> and <a href="https://web.archive.org/web/20250701130800/https://www.reddit.com/r/whatisit/comments/1lp0esy/student_didnt_answer_any_questions_on_the_exam/">13:08 UTC</a>).</li>
<li><a href="https://www.reddit.com/user/Feop1">u/Feop1</a>, r/Cipher repost: <a href="https://www.reddit.com/r/Cipher/comments/1lp3kd2/this_post_appeared_in_my_front_page_can_anyone/">reddit.com/r/Cipher/comments/1lp3kd2</a>.</li>
<li>r/Cipher commenters: u/Schwimbus (summary of the original thread: pretend writing), u/sometimes-no (English&ndash;Cyrillic cipher?), u/Myamymyself (not Cyrillic; Polish/German letter forms), u/Radamat (shorthand?), u/banjolebb (not shorthand), u/4Crumpet (&ldquo;It says ignore this&rdquo;), u/Lootylooty (S&uuml;tterlin link), u/SeaworthinessTall201 (&ldquo;Looks German&rdquo;; shown as [deleted] in the saved page).</li>
<li>r/whatisit commenters quoted or credited: u/InternationalAnimal (pretend writing, top reply), u/Orb-of-Muck (four h's in a row means gibberish), u/barnowl1980 (repeated words are easy to fake), u/TheDixonCider420420 and u/bonefawn (the &ldquo;hhh&rdquo; chains), u/mayor1010, u/yumeryuu and u/Tall-Concern8603 (the exact repetition), u/VoidCoelacanth (a 3-sign word that looks like &ldquo;AND&rdquo;), u/Puzzleheaded-Eye6596 (try a simple substitution, done in &sect;8), u/semanticprison (read a &ldquo;backwards 5&rdquo; sign as <i>e</i>), u/Avayeon, u/Copropositor and others (Cyrillic), u/Emergency_Problem101 (&ldquo;not &hellip; of any natural language&rdquo;), u/_Z_y_x_w and u/__Josh_ (not German / not S&uuml;tterlin), u/Radamat and u/Symbroson (shorthand), u/GabenIsReal (no language triples letters; repeats cluster), u/repurposer and u/michaelrshaver (&ldquo;asemic writing&rdquo;: the right term), u/NousSommesSiamese (automatic writing), u/visveritatis, u/philosophywolfe and u/Beneficial_Alps_1338 (not Kurrent, not German, not Russian/Ukrainian), u/snaphat (inconsistent chatbot answers), u/CraftFamiliar5243 (&ldquo;speaking in tongues in longhand&rdquo;), u/Medical-Lie-7416, u/Nordicat, u/Seathing, u/Shadowfalx, and the chatbot-reading posters listed in &sect;12.</li>
<li>Archives: <a href="https://web.archive.org/">Wayback Machine</a> (thread and 1080 px image preview); <a href="https://pullpush.io/">PullPush</a> (comment archive).</li>
<li>Comparison texts: <a href="https://www.gutenberg.org/">Project Gutenberg</a> e-books 1342, 2701, 1661, 84, 98, 345 (English), 22367, 2229, 5323 (German), 31536, 27081 (Polish).</li>
<li>S&uuml;tterlin sample: <a href="https://commons.wikimedia.org/wiki/File:S%C3%BCtterlinschrift.png">Wikimedia Commons</a>, CC BY-SA 3.0.</li>
</ul>

<h2 id="files">15. Files</h2>
<ul>
<li><code>src/</code>: <a href="src/original_whatisit_1lp0esy_1080.jpg">original photo, 1080 px</a>; the r/Cipher gallery images <a href="src/vedmlmnkz9af1.jpg">vedmlmnkz9af1.jpg</a> (photo, 720 px) and <a href="src/p8c1imnkz9af1.jpg">p8c1imnkz9af1.jpg</a> (screenshot); <a href="src/thread.json">thread.json</a> (r/Cipher post and comments from the saved page); <a href="src/pullpush_comments_1lp3kd2.json">pullpush_comments_1lp3kd2.json</a>; <a href="src/original_thread_wayback.json">original_thread_wayback.json</a> (r/whatisit, from Wayback); <code>pullpush_comments_1lp0esy_p*.json</code> (r/whatisit, PullPush); the raw Wayback HTML (<code>original_thread_wayback_20250701134728.html.gz</code>).</li>
<li><code>results/</code>: <a href="results/transcription.txt">transcription.txt</a>, <a href="results/word_boxes.json">word_boxes.json</a>, <a href="results/stats.json">stats.json</a>, <a href="results/monosub_attempt.json">monosub_attempt.json</a>, <a href="results/repeat_clustering.json">repeat_clustering.json</a>.</li>
<li><code>work/</code>: <code>extract_thread.py</code> (comments from saved HTML), <code>fetch_pullpush.sh</code> / <code>fetch_pullpush_desc.sh</code>, <code>line_profile.py</code>, <code>line_crops.py</code>, <code>crops.py</code>, <code>segment_words.py</code> (word boxes), <code>draw_boxes.py</code>, <code>make_figures.py</code>, <code>analyze.py</code> (statistics and baselines), <code>monosub_attempt.py</code> (annealing solver and sanity check), <code>repeat_clustering.py</code>, <code>scan_comments.py</code>, <code>build_report.py</code> (this page).</li>
<li><code>img/</code>: page photo, h-chain and stock-word figures, S&uuml;tterlin sample.</li>
</ul>
</main>
<script>
const D = {json.dumps(DATA, ensure_ascii=False)};
// ---------- overlay
const ov = document.getElementById('ov'), info = document.getElementById('ovinfo');
const all = [];
D.boxes.forEach(L => L.boxes.forEach((b, j) => {{
  const t = L.tokens[j], w = t.replace(/[.,\\-]/g, '');
  const d = document.createElement('div'); d.className = 'bx';
  d.style.left = (100*b[0]/D.W) + '%'; d.style.top = (100*b[2]/D.H) + '%';
  d.style.width = (100*(b[1]-b[0])/D.W) + '%'; d.style.height = (100*(b[3]-b[2])/D.H) + '%';
  const lb = document.createElement('span'); lb.className = 'lb'; lb.textContent = w; d.appendChild(lb);
  d.dataset.w = w; d.title = 'line ' + L.line + ', word ' + (j+1) + ': ' + w;
  d.addEventListener('mouseenter', () => {{ info.textContent = d.title; }});
  d.addEventListener('click', () => {{
    clearAll(); const n = all.filter(x => x.dataset.w === w);
    n.forEach(x => x.classList.add('same'));
    info.textContent = '"' + w + '" occurs ' + n.length + ' time' + (n.length > 1 ? 's' : '') + ' on the page';
  }});
  ov.appendChild(d); all.push(d);
}}));
function clearAll() {{ all.forEach(x => x.classList.remove('same', 'chain', 'c0', 'c1', 'c2', 'c3'));
  document.getElementById('stockLeg').style.display = 'none'; ['bChain','bStock'].forEach(i => document.getElementById(i).classList.remove('on')); }}
document.getElementById('bLab').onclick = e => {{ ov.classList.toggle('labels'); e.target.classList.toggle('on'); }};
document.getElementById('bClr').onclick = () => {{ clearAll(); info.innerHTML = '&nbsp;'; }};
document.getElementById('bChain').onclick = e => {{ clearAll(); e.target.classList.add('on');
  const n = all.filter(x => /(.)\\1\\1/.test(x.dataset.w)); n.forEach(x => x.classList.add('chain'));
  info.textContent = n.length + ' words contain 3 or more identical signs in a row'; }};
document.getElementById('bStock').onclick = e => {{ clearAll(); e.target.classList.add('on');
  const S = ['2Nz', 'oTH', 'huRen', 'hH']; let k = 0;
  all.forEach(x => {{ const i = S.indexOf(x.dataset.w); if (i >= 0) {{ x.classList.add('c' + i); k++; }} }});
  document.getElementById('stockLeg').style.display = ''; info.textContent = k + ' of 237 words are one of these four'; }};
// ---------- chart (grouped columns)
(function () {{
  const C = D.chart, el = document.getElementById('chart'), tip = document.getElementById('tip');
  const cols = ['var(--s1)', 'var(--s2)', 'var(--s3)', 'var(--s4)'];
  document.getElementById('leg').innerHTML = C.series.map((s, i) => '<span><span class="sw" style="background:' + cols[i] + '"></span>' + s.name + '</span>').join('');
  const W = 760, H = 280, m = {{l: 44, r: 10, t: 12, b: 28}}, pw = W - m.l - m.r, ph = H - m.t - m.b;
  const vmax = 0.30, y = v => m.t + ph - ph * v / vmax;
  let s = '<svg viewBox="0 0 ' + W + ' ' + H + '" width="100%" style="max-width:' + W + 'px" role="img" aria-label="Grouped column chart of the share of the commonest signs">';
  for (let g = 0; g <= 0.30001; g += 0.05) s += '<line x1="' + m.l + '" x2="' + (W - m.r) + '" y1="' + y(g) + '" y2="' + y(g) + '" stroke="#e6e6df" stroke-width="1"/><text x="' + (m.l - 6) + '" y="' + (y(g) + 4) + '" font-size="11" text-anchor="end" fill="#666662">' + Math.round(g * 100) + '%</text>';
  const gw = pw / C.labels.length, bw = Math.min(16, (gw - 14) / C.series.length - 2);
  C.labels.forEach((lab, i) => {{
    const x0 = m.l + i * gw + (gw - C.series.length * (bw + 2)) / 2;
    C.series.forEach((se, k) => {{
      const v = se.v[i], x = x0 + k * (bw + 2), yy = y(v), h = m.t + ph - yy;
      s += '<path d="M' + x + ',' + (m.t + ph) + 'V' + (yy + 4) + 'q0,-4 4,-4h' + (bw - 8) + 'q4,0 4,4V' + (m.t + ph) + 'Z" fill="' + cols[k] + '"/>';
      s += '<rect x="' + (x - 1) + '" y="' + m.t + '" width="' + (bw + 2) + '" height="' + ph + '" fill="transparent" data-t="' + se.name + ', sign ' + lab + ': ' + (v * 100).toFixed(1) + '%"/>';
    }});
    s += '<text x="' + (m.l + i * gw + gw / 2) + '" y="' + (H - 8) + '" font-size="11" text-anchor="middle" fill="#666662">' + lab + '</text>';
  }});
  s += '<line x1="' + m.l + '" x2="' + (W - m.r) + '" y1="' + (m.t + ph) + '" y2="' + (m.t + ph) + '" stroke="#bdbdb5"/></svg>';
  el.insertAdjacentHTML('beforeend', s);
  el.querySelectorAll('rect[data-t]').forEach(r => {{
    r.addEventListener('mousemove', ev => {{ const bb = el.getBoundingClientRect(); tip.style.display = 'block'; tip.textContent = r.dataset.t;
      tip.style.left = (ev.clientX - bb.left + 12) + 'px'; tip.style.top = (ev.clientY - bb.top - 28) + 'px'; }});
    r.addEventListener('mouseleave', () => tip.style.display = 'none');
  }});
}})();
// ---------- generator
const TOK = []; D.boxes.forEach(L => L.tokens.forEach(t => {{ const w = t.replace(/[.,\\-]/g, ''); if (w && w !== '[X]') TOK.push(w); }}));
const cnt = {{}}; TOK.forEach(w => cnt[w] = (cnt[w] || 0) + 1);
const stock = Object.entries(cnt).filter(e => e[1] > 1), stockN = stock.reduce((a, e) => a + e[1], 0), pStock = stockN / TOK.length;
const M = {{}};
TOK.forEach(w => {{ const s = '^^' + w + '$'; for (let i = 2; i < s.length; i++) {{ const k = s.slice(i - 2, i); (M[k] = M[k] || []).push(s[i]); }} }});
function pick(a) {{ return a[Math.floor(Math.random() * a.length)]; }}
function newWord() {{ for (let tries = 0; tries < 50; tries++) {{ let k = '^^', w = ''; while (true) {{ const c = pick(M[k]); if (c === '$') break; w += c; k = k[1] + c; if (w.length > 18) break; }}
  if (w.length >= 2 && !cnt[w]) return w; }} return 'hhh'; }}
function stockWord() {{ let r = Math.random() * stockN; for (const [w, c] of stock) {{ r -= c; if (r < 0) return w; }} return stock[0][0]; }}
function gen(n) {{ const out = []; for (let i = 0; i < n; i++) {{ const k = 7 + Math.floor(Math.random() * 4), ws = [];
  for (let j = 0; j < k; j++) {{ let w = Math.random() < pStock ? stockWord() : newWord(); if (Math.random() < 0.035) w += '.'; ws.push(w); }} out.push(ws.join(' ')); }} return out.join('\\n'); }}
document.getElementById('gGo').onclick = () => document.getElementById('gOut').textContent = gen(+document.getElementById('gN').value || 6);
document.getElementById('gTest').onclick = () => {{ document.getElementById('tIn').value = document.getElementById('gOut').textContent; runTest(); }};
document.getElementById('gOut').textContent = gen(6);
// ---------- tester
const PAGE = {json.dumps(chr(10).join(trans_lines), ensure_ascii=False)};
const ENG = "It is a truth universally acknowledged, that a single man in possession of a good fortune, must be in want of a wife. However little known the feelings or views of such a man may be on his first entering a neighbourhood, this truth is so well fixed in the minds of the surrounding families, that he is considered the rightful property of some one or other of their daughters. My dear Mr. Bennet, said his lady to him one day, have you heard that Netherfield Park is let at last? Mr. Bennet replied that he had not. But it is, returned she; for Mrs. Long has just been here, and she told me all about it.";
function runTest() {{
  const txt = document.getElementById('tIn').value;
  const words = txt.split(/\\s+/).map(w => w.replace(/[.,;:!?"'()\\[\\]\\-]/g, '')).filter(w => w && w !== 'X');
  const s = words.join(''); const n = s.length; if (n < 20) {{ document.getElementById('tOut').innerHTML = '<p class="small">Need at least 20 signs.</p>'; return; }}
  const c = {{}}; for (const ch of s) c[ch] = (c[ch] || 0) + 1;
  const sorted = Object.entries(c).sort((a, b) => b[1] - a[1]);
  let ic = 0; for (const v of Object.values(c)) ic += v * (v - 1); ic /= n * (n - 1);
  let runs = 0, maxr = 1, wr = 0; for (const w of words) {{ let has = false; for (let i = 0; i < w.length;) {{ let j = i; while (j < w.length && w[j] === w[i]) j++; const r = j - i; if (r >= 3) {{ runs++; has = true; }} if (r > maxr) maxr = r; i = j; }} if (has) wr++; }}
  const top = sorted[0][1] / n, rpk = 1000 * runs / n;
  const B = D.base, lim = k => Math.max(...Object.values(B).map(b => b[k].max)), lo = k => Math.min(...Object.values(B).map(b => b[k].min));
  const row = (lab, v, ok, rng) => '<tr><td>' + lab + '</td><td class="num">' + v + '</td><td class="num small">' + rng + '</td><td class="' + (ok ? 'verdict-ok">language-like' : 'verdict-bad">outside every language') + '</td></tr>';
  let h = '<table><thead><tr><th>measure</th><th class="num">your text</th><th class="num">range in real text (English/German/Polish)</th><th></th></tr></thead><tbody>';
  h += row('signs / distinct signs', n + ' / ' + sorted.length, true, '');
  h += row('commonest sign "' + sorted[0][0] + '" share', (100 * top).toFixed(1) + '%', top <= lim('top_symbol_share'), (100 * lo('top_symbol_share')).toFixed(1) + '–' + (100 * lim('top_symbol_share')).toFixed(1) + '%');
  h += row('index of coincidence', ic.toFixed(3), ic <= lim('IC') + 0.005, lo('IC').toFixed(3) + '–' + lim('IC').toFixed(3));
  h += row('runs of 3+ identical signs per 1000', rpk.toFixed(2), rpk <= lim('runs_ge3_per_1000'), '0–' + lim('runs_ge3_per_1000').toFixed(2));
  h += row('longest run', maxr, maxr <= lim('max_run'), '1–' + lim('max_run'));
  h += '</tbody></table><p class="small">Words with a 3+ run: ' + wr + ' of ' + words.length + '. Ranges come from 300 random 237-word passages per language; a short text naturally spreads wider.</p>';
  document.getElementById('tOut').innerHTML = h;
}}
document.getElementById('tGo').onclick = runTest;
document.getElementById('tPage').onclick = () => {{ document.getElementById('tIn').value = PAGE; runTest(); }};
document.getElementById('tEng').onclick = () => {{ document.getElementById('tIn').value = ENG; runTest(); }};
document.getElementById('tIn').value = PAGE; runTest();
</script>
</body></html>
"""
open('index.html', 'w', encoding='utf-8').write(HTML)
print('index.html', len(HTML))
