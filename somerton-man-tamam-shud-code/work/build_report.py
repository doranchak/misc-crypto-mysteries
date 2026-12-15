"""Build ../index.html (the one report page) from ../results/*.json.

Run:  /opt/homebrew/bin/python3.11 build_report.py
All paths are relative to this script's folder.  The page is static, self-contained and Liquid-safe.
"""
import html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
R = os.path.join(ROOT, 'results')


def J(name):
    return json.load(open(os.path.join(R, name)))


E = html.escape
glyphs = J('glyphs.json')
stats = J('stats.json')
scan = J('scan_summary.json')
scan_best = J('scan_best.json')
rub = J('rubaiyat_match.json')
ciph = J('cipher_tests.json')
mono = J('mono_sa.json')
rail = J('railway_test.json')
backr = J('backronyms.json')
indep = J('indep_expect.json')
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
IMG_W, IMG_H = 1802, 1440
import sys
sys.path.insert(0, os.path.join(HERE, 'slipscan'))
from report_section import section as slipscan_section
SS = slipscan_section(200)

# ----------------------------------------------------------------------------- helpers

def table(head, rows, cls=''):
    h = ''.join('<th>%s</th>' % c for c in head)
    b = ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % c for c in r) for r in rows)
    return '<table class="%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (cls, h, b)


def f1(x):
    return '%.1f' % x


def sprite(box, maxw=130, maxh=70, cap=0.35):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    s = min(cap, maxw / w, maxh / h)
    return ('<span class="spr" style="width:%dpx;height:%dpx;background-size:%dpx %dpx;'
            'background-position:-%dpx -%dpx"></span>' % (round(w * s), round(h * s), round(IMG_W * s),
                                                           round(IMG_H * s), round(x0 * s), round(y0 * s)))


def mark_mismatch(pattern_sets, initials):
    out = []
    for s, c in zip(pattern_sets, initials):
        out.append('<b class="ok">%s</b>' % c if c in s else '<b class="bad">%s</b>' % c)
    return ''.join(out)


PATSETS = {'L1': ['MW'] + list('RGOABABD'), 'L1W': ['W'] + list('RGOABABD'),
           'L3': ['MWN'] + list('TBIMPANETP'), 'L4': list('MLIABOAIAQC'), 'L4noO': list('MLIABAIAQC'),
           'L5': ['IV'] + list('TTMTSAMST') + ['GC', 'A', 'BR']}

# ----------------------------------------------------------------------------- transcription table
pos_in_line = {}
trows = []
for g in glyphs:
    ln = g['line']
    if g['read'].isalpha() and len(g['read']) == 1 and ln > 0:
        pos_in_line[ln] = pos_in_line.get(ln, 0) + 1
        pos = str(pos_in_line[ln])
    else:
        pos = '&ndash;'
    disputed = bool(g['alts'])
    rd = {'x': 'x (mark)', '_': '(stroke)', '.': '(dot)'}.get(g['read'], g['read'])
    trows.append(['%d' % g['id'], 'mark' if ln == 0 else str(ln), pos, sprite(g['box']),
                  '<b class="%s">%s</b>' % ('disp' if disputed else '', E(rd)),
                  E(', '.join(g['alts'])) or '&ndash;', E(g['note'])])
transcription_table = table(['#', 'line', 'pos', 'image', 'reading', 'alternatives', 'what the photograph shows'],
                            trows, 'tt')

# letter -> positions (police reading, struck line kept separate)
LINES = {1: 'MRGOABABD', 2: 'MLIAOI', 3: 'MTBIMPANETP', 4: 'MLIABOAIAQC', 5: 'ITTMTSAMSTGAB'}
lp = {}
for ln, s in LINES.items():
    for i, c in enumerate(s):
        lp.setdefault(c, []).append('%d.%d' % (ln, i + 1))
live = ''.join(LINES[k] for k in (1, 3, 4, 5))
initf = stats['model_freqs']['English word initials (prose)']
textf = stats['model_freqs']['English running text (letters)']
krows = []
for c in A:
    n_live = live.count(c)
    n_all = n_live + LINES[2].count(c)
    if n_all == 0:
        continue
    krows.append([c, str(n_live), str(n_all), ' '.join(lp[c]),
                  '%.1f' % (44 * initf[A.index(c)]), '%.1f' % (44 * textf[A.index(c)])])
absent = ''.join(c for c in A if c not in lp)
key_table = table(['letter', 'count (44 live)', 'count incl. struck', 'positions (line.position)',
                   'expected if English initials', 'expected if running English'], krows, 'num')

# ----------------------------------------------------------------------------- stats A
order = sorted(stats['A_unigram']['police'].items(), key=lambda kv: -kv[1]['ll'])
arows = []
for k, v in order:
    w = stats['A_unigram']['wikipedia'][k]
    pct = f1(v['percentile']) if not k.startswith('Uniform') else 'n/a (every string equally likely)'
    arows.append([E(k), f1(v['ll']), '%+.1f' % v['log10_bf_vs_best'], pct, f1(w['ll']), '%+.1f' % w['log10_bf_vs_best']])
statsA_table = table(['letter model', 'log-lik. (police)', 'log10 BF vs best', 'percentile of code among 44-letter samples',
                      'log-lik. (Wikipedia W-reading)', 'log10 BF'], arows, 'num')

varrows = []
for v in ('police', 'wikipedia', 'abbott09', 'noXdO', 'V_R'):
    r = stats['A_unigram'][v]
    best = max(r, key=lambda k: r[k]['ll'])
    varrows.append([v, E(best), '%+.1f' % r['English running text (letters)']['log10_bf_vs_best'],
                    '%+.1f' % r['Horse names: first letter']['log10_bf_vs_best'],
                    '%+.1f' % r['Uniform random']['log10_bf_vs_best'],
                    '%+.1f' % r['German word initials']['log10_bf_vs_best']])
statsA_var_table = table(['reading', 'best model', 'running English text', 'horse names (1st letter)', 'uniform random', 'German initials'],
                         varrows, 'num')

# B confusion
B = stats['B_confusion']
cands = B['candidates']
brows = []
for k, row in B['rows'].items():
    brows.append([E(k)] + ['<span class="%s">%s</span>' % ('hi' if row[c] == max(row.values()) else '', f1(row[c])) for c in cands])
statsB_table = table(['true source of a 44-letter sample'] + ['% classified as: ' + E(c) for c in cands], brows, 'num')

# IC
ic = stats['IC']
icrows = [[E(k), '%.4f' % v['mean'], '%.4f&ndash;%.4f' % (v['p05'], v['p95']), f1(100 * v['frac_ge_code'])]
          for k, v in ic['classes'].items()]
ic_table = table(['44-letter samples of', 'mean IC', '5&ndash;95 % range', '% with IC &ge; code'], icrows, 'num')
C = stats['C_identity']

# D order
D = stats['D_order']
drows = []
for k, v in D.items():
    corp, n = k.split('_')
    drows.append(['%s initials, %s-gram' % (corp, n[1]), f1(v['police']), f1(v['wikipedia']),
                  f1(v['control_real_initialisms']['median']), '%.0f %%' % (100 * v['control_real_initialisms']['frac_ge95']),
                  f1(v['control_iid_letters']['median']), '%.0f %%' % (100 * v['control_iid_letters']['frac_ge95'])])
statsD_table = table(['model', 'code (police)', 'code (W-reading)', 'real initialisms: median', 'real: share &ge; 95',
                      'i.i.d. letters: median', 'i.i.d.: share &ge; 95'], drows, 'num')
Ecol = stats['E_columnA']
F = stats['F_MW']

# ----------------------------------------------------------------------------- scan
tot = scan['totals']
pc = scan['permutation_comparison']
srows = []
for ln in ('L1', 'L3', 'L4', 'L5'):
    for k in sorted(pc[ln], key=lambda x: (len(x), x)):
        if not k.isdigit():
            continue
        v = pc[ln][k]
        if v['real'] == 0 and v['perm_max'] == 0:
            continue
        srows.append([ln, k, str(v['real']), f1(v['perm_mean']), '%d&ndash;%d' % (v['perm_min'], v['perm_max']),
                      '%d / 20' % v['real_rank'], '%.3g' % indep[ln][k]['expected']])
scan_perm_table = table(['line', 'mismatches k', 'hits: real line', 'hits: mean of 20 shuffles', 'shuffle range',
                         'shuffles with fewer hits', 'expected if initials independent'], srows, 'num')
exact_rows = [[ln, PATSETS.get(ln) and ''.join('[%s]' % s if len(s) > 1 else s for s in PATSETS[ln]) or '', str(indep[ln]['0']['observed']),
               '%.2g' % indep[ln]['0']['expected']] for ln in ('L1', 'L3', 'L4', 'L4noO', 'L5')]
scan_exact_table = table(['line', 'pattern searched', 'exact hits found', 'exact hits expected by chance'], exact_rows, 'num')

nm_rows = []
seen = set()
for m in scan_best:
    key = (m['book'], m['snippet'])
    if key in seen:
        continue
    seen.add(key)
    title = m['title']
    if m['book'].startswith('8534'):
        title = 'Daily Strength for Daily Needs'
    title = re.sub(r',?\s*(by|Volume.*)$', '', title.strip()).strip(' ,') if title != '?' else '?'
    pid = m['book'].split('-')[0]
    nm_rows.append([m['line'], str(m['mismatches']), '<span class="mono">%s</span>' % mark_mismatch(PATSETS[m['line']], m['initials']),
                    '&ldquo;%s&rdquo;' % E(m['snippet'].strip()),
                    '%s, <i>%s</i> (<a href="https://www.gutenberg.org/ebooks/%s">PG %s</a>)' % (E(m['author']), E(title), pid, pid)])
nearmiss_table = table(['line', 'mismatches', 'initials (red = mismatch)', 'words', 'source'], nm_rows)

# ----------------------------------------------------------------------------- Rubaiyat
rrows = []
for ed in ('ed1', 'ed2', 'ed3', 'ed4', 'ed5'):
    for ln in ('line1', 'line2', 'line3', 'line4'):
        x = rub[ed][ln]
        rrows.append([ed.replace('ed', 'ed. '), x['pattern'], str(x['best_mismatches']), str(x['n_best']),
                      '%.2f' % x['perm_mean_best'], str(x['perm_min'])])
rub_table = table(['FitzGerald edition', 'code line', 'best mismatches', 'windows at best', 'same for shuffled line: mean best', 'shuffled: min'],
                  rrows, 'num')

# ----------------------------------------------------------------------------- ciphers
ref = ciph['ref']
rk = ciph['running_key_police']
rkrows = []
for src, modes in rk.items():
    best = max(modes.items(), key=lambda kv: kv[1]['score'])
    rkrows.append([E(src.replace('rub', 'Rubaiyat ed.').replace('_letters', ' (letters)').replace('_initials', ' (word initials)').replace('kjv', 'KJV Bible')),
                   ' / '.join(f1(modes[m]['score']) for m in ('vigenere', 'beaufort', 'variant')), {'vigenere': 'Vigen&egrave;re', 'beaufort': 'Beaufort', 'variant': 'variant'}[best[0]]])
rk_table = table(['key text', 'best score: Vigen&egrave;re / Beaufort / variant', 'best mode'], rkrows, 'num')
vc = ciph['vigenere_calibration']
vrows = [[p, '%d / 10' % v['planted_recovered'], f1(v['planted_mean']), f1(v['null_mean']), f1(v['null_max']), f1(v['code'])]
         for p, v in vc.items()]
vig_table = table(['period', 'planted English recovered', 'planted score', 'null (shuffled code) mean', 'null max', 'code'], vrows, 'num')

ciph_summary = table(['test', 'calibration (planted controls)', 'code result', 'verdict'], [
    ['Caesar (26 shifts)', 'English 44-letter texts score %.0f (5th pct %.0f); random letters %.0f (99th pct %.0f)' % (ref['english44_mean'], ref['english44_p05'], ref['random44_mean'], ref['random44_p99']),
     'best %.1f (police), %.1f (W-reading)' % (ciph['caesar']['police']['best_score'], ciph['caesar']['wikipedia']['best_score']), 'no'],
    ['Running key / one-time pad with FitzGerald ed. 1&ndash;5 (letters and word initials) and KJV, Vigen&egrave;re + Beaufort + variant, every offset',
     '%d / %d planted Rubaiyat-key encryptions recovered (mean score %.0f)' % (ciph['running_key_planted']['recovered'], ciph['running_key_planted']['n'], ciph['running_key_planted']['mean_score']),
     'best %.1f; null (shuffled code) mean %.1f, 95th pct %.1f &rarr; code at %.0fth pct' % (ciph['running_key_null']['code_best'], ciph['running_key_null']['null_mean'], ciph['running_key_null']['null_p95'], ciph['running_key_null']['code_percentile']),
     'no (best = chance, far below English)'],
    ['Periodic Vigen&egrave;re, periods 3&ndash;6 (coordinate ascent)', '10 / 10 planted recovered at each period', 'scores equal to shuffled-code nulls (table below)', 'no'],
    ['Monoalphabetic substitution (C simulated annealing, 5-grams, 50 restarts &times; 1M steps)',
     'planted English: %.0f %% fully solved, %.0f %% chars correct, 100 %% found score &ge; true; planted <i>initialisms</i>: 0 %% solved' % (100 * mono['planted']['frac_solved'], 100 * mono['planted']['mean_char_acc']),
     'best %.1f (police) / %.1f (W); shuffled-code null mean %.1f, max %.1f &rarr; %.0fth / %.0fth pct' % (mono['code']['police'], mono['code']['wikipedia'], mono['null_perm']['mean'], mono['null_perm']['max'], mono['code_percentile_vs_null']['police'], mono['code_percentile_vs_null']['wikipedia']),
     'no (pseudo-English of the kind any 44 letters give)'],
    ['Playfair', 'structural test', 'all four lines have odd length; the text contains the doubled pair TT', 'excluded unless nulls were added'],
])

# ----------------------------------------------------------------------------- railway
rrows2 = []
for s, v in rail['lines'].items():
    rrows2.append([s, '%.2f km' % v['mean_leg_km'], '%.2f km' % v['perm_mean'], '%.0f %%' % (100 * v['perm_frac_shorter']),
                   '%.2f km' % v['random_letters_mean'], E(' &rarr; '.join(x.replace(' railway station', '') for x in v['route'][:6])) .replace('&amp;rarr;', '&rarr;') + ' &hellip;'])
rail_table = table(['line', 'shortest route: mean leg', 'same letters shuffled: mean', 'shuffles with a shorter route', 'random letters: mean', 'route found (start)'],
                   rrows2, 'num')

# ----------------------------------------------------------------------------- backronyms
brows2 = []
for pat in ('MRGOABABD', 'WRGOABABD', 'MLIAOI', 'MTBIMPANETP', 'MLIABOAIAQC', 'ITTMTSAMSTGAB'):
    ex = [x for x in backr.get(pat, []) if 'rodesia' not in x][:4]
    brows2.append([pat, '<br>'.join('&ldquo;%s&rdquo;' % E(x) for x in ex)])
backr_table = table(['code line', 'machine-made sentences with exactly these initials (word-bigram beam search over Gutenberg prose)'], brows2)

# ----------------------------------------------------------------------------- data for JS
models_js = {k: [round(x, 6) for x in v] for k, v in stats['model_freqs'].items()}
ed1 = open(os.path.join(R, 'rubaiyat_ed1.txt'), encoding='utf-8').read()
ed5 = open(os.path.join(R, 'rubaiyat_ed5.txt'), encoding='utf-8').read()
DATA = {'glyphs': glyphs, 'models': models_js, 'nwords': tot['words'], 'img': [IMG_W, IMG_H],
        'rub1': ed1, 'rub5': ed5}
data_js = json.dumps(DATA, ensure_ascii=False).replace('</', '<\\/')

# ----------------------------------------------------------------------------- file list
DESC = {
    'index.html': 'this report',
    'img/SomertonManCode_commons.jpg': 'the police/Advertiser photograph of the code page (Wikimedia Commons, public domain, 1802&times;1440); identical to Cipher Foundation scan #1',
    'img/cf_Code_14412.jpg': 'Cipher Foundation scan #2 (1985&times;1959), passed to Marcel Varallo',
    'img/cf_Code_trish_16412.jpg': 'Cipher Foundation scan #3 (2407&times;1900), passed to Marcel Varallo',
    'img/Actual-tamam-shud.jpg': 'the &ldquo;Tam&aacute;m Shud&rdquo; slip (Wikimedia Commons, public domain)',
    'img/annotated.png': 'glyph boxes drawn on the photograph (red = disputed reading)',
    'img/mw_compare.png': 'every M/W-like glyph side by side',
    'img/letter_frequencies.png': 'code letter counts vs. expected counts under three models',
    'work/glyphs.py': 'glyph-by-glyph transcription (boxes, readings, alternatives, notes) &rarr; results/glyphs.json, img/annotated.png',
    'work/mw_compare.py': 'builds img/mw_compare.png',
    'work/common.py': 'tokeniser, initials, reading variants',
    'work/fetch_reddit.sh': 'Arctic Shift fetches of Reddit posts/comments',
    'work/fetch_reddit_retry.sh': 'retry with back-off for Arctic Shift time-outs',
    'work/fetch_pelling.sh': 'ciphermysteries.com posts via the WordPress REST API',
    'work/fetch_horses.sh': 'Wikipedia wikitext of Australian race-winner lists',
    'work/parse_horses.py': '1,811 race-winner names 1850&ndash;1959 &rarr; results/horse_names.json',
    'work/wp2txt.py': 'WordPress JSON &rarr; text', 'work/html2txt.py': 'HTML &rarr; text',
    'work/feed.py': 'streams Project Gutenberg parquet shards as plain text records (header/footer stripped)',
    'work/initscan.c': 'C scanner: approximate initial-letter matching with ambiguity sets over the whole corpus',
    'work/make_patterns.py': 'patterns for the scan: 5 lines + reading variants + 20 shuffles per line + 6 planted controls',
    'work/run_scan.sh': 'runs feed.py | initscan over all shards in parallel',
    'work/summarize_scan.py': 'scan histograms, planted-control check, shuffle comparison',
    'work/book_titles.py': 'titles/authors for the best near-misses &rarr; results/scan_best.json',
    'work/indep_expect.py': 'expected scan counts if initials were independent &rarr; results/indep_expect.json',
    'work/build_models.py': 'letter models (prose/poetry/verse-line initials, running text, KJV, Rubaiyat, horse names, 7 other languages) and 44-letter control samples',
    'work/rubaiyat.py': 'FitzGerald editions 1&ndash;5 as plain text',
    'work/rubaiyat_match.py': 'best initial-letter alignment of each line in each edition, with shuffled controls',
    'work/stats_tests.py': 'statistics A&ndash;F and the frequency figure',
    'work/cipher_tests.py': 'Caesar, running key/OTP, periodic Vigen&egrave;re, Playfair (+ a weak Python mono SA superseded by monosa.c)',
    'work/monosa.c': 'C simulated-annealing monoalphabetic solver (AZdecrypt 5-gram table)',
    'work/mono_inputs.py': 'code variants, planted controls and shuffled nulls for monosa',
    'work/mono_eval.py': 'scores monosa output against truth &rarr; results/mono_sa.json',
    'work/railway_test.py': 'Adelaide railway-station route test with shuffled/random controls',
    'work/backronyms.py': 'word-bigram beam search producing sentences with given initials',
    'work/build_report.py': 'builds this page from results/*.json and work/report_template.html',
    'work/slipscan/slipscan.c': 'slip scan: vectorised local alignment of word initials against any stretch of the code (&le; 3 slips, optional struck line and crossed-out O)',
    'work/slipscan/make_patterns.py': 'slip-scan patterns: the code as one path with optional parts, plus 7 within-line shuffles',
    'work/slipscan/feed.py': 'slip scan: turns every corpus format (parquet, BNC XML, mail archives, tarballs, Reddit JSON, Gutenberg zips) into documents',
    'work/slipscan/wikistrip.c': 'slip scan: MediaWiki XML dump &rarr; plain article text, fanned out to parallel scanners',
    'work/slipscan/run_scan.sh': 'slip scan over the downloaded corpora (16 jobs in parallel)',
    'work/slipscan/run_stream.sh': 'slip scan of one large compressed stream (Reddit dumps) through several scanners',
    'work/slipscan/run_wiki2017.sh': 'slip scan of the 2017 Wikipedia dump',
    'work/slipscan/run_share.sh': 'slip scan of the corpus-archive collections (BNC, BookCorpus, e-mail, Gutenberg DVD, ...)',
    'work/slipscan/aggregate.py': 'slip scan: merges overlapping hits, re-aligns them exactly, merges duplicates, null statistics &rarr; results/slipscan_*.json',
    'work/slipscan/report_section.py': 'HTML tables for the slip-scan section',
    'results/slipscan_summary.json': 'slip scan: corpus sizes, best scores and match counts for the code and its 7 shuffles, per corpus',
    'results/slipscan_all.tsv': 'slip scan: every distinct run scoring 8 or more, best first (score, slips, code letters, words, source)',
    'results/slipscan_hits.json': 'slip scan: the 300 best distinct runs with word-by-word alignments and sources, plus runs from texts about the case',
    'work/report_template.html': 'page template (prose, CSS, viewer and tester JavaScript)',
    'results/glyphs.json': 'the transcription: 53 marks with boxes, readings, alternatives, notes',
    'results/stats.json': 'statistics A&ndash;F, the letter models used by the viewer',
    'results/models.json': 'letter, initial-letter and initial n-gram counts for every corpus',
    'results/controls.json': '44-letter control samples of known origin',
    'results/patterns.tsv': 'scan patterns (lines, variants, shuffles, planted controls)',
    'results/planted.json': 'the six planted scan controls',
    'results/scan_summary.json': 'scan totals, histograms, planted check, shuffle comparison',
    'results/scan_matches.tsv': 'all reported near-matches (&le; 2&ndash;3 mismatches) with snippets',
    'results/scan_best.json': 'best near-misses with titles and authors',
    'results/indep_expect.json': 'expected vs observed scan counts',
    'results/rubaiyat_ed1.txt': 'FitzGerald 1859 text (public domain)', 'results/rubaiyat_ed2.txt': 'FitzGerald 1868 text',
    'results/rubaiyat_ed3.txt': 'FitzGerald 1872 text', 'results/rubaiyat_ed4.txt': 'FitzGerald 1879 text',
    'results/rubaiyat_ed5.txt': 'FitzGerald 1889 text',
    'results/rubaiyat_match.json': 'Rubaiyat alignment results with shuffled controls',
    'results/cipher_tests.json': 'Caesar / running key / Vigen&egrave;re / Playfair scores and calibration',
    'results/cipher_candidates.txt': 'best cipher-test decryptions (none reads as language)',
    'results/mono_inputs.json': 'inputs for monosa (code, planted, nulls)',
    'results/mono_sa_raw.tsv': 'monosa output: score, key, pseudo-plaintext',
    'results/mono_sa.json': 'monosa summary',
    'results/railway_test.json': 'railway-route test',
    'results/horse_names.json': '1,811 race winners 1850&ndash;1959 with race and year',
    'results/backronyms.json': 'machine-made sentences with the code initials',
    'src/catalog_reddit_posts.jsonl': 'Reddit posts matched by the crypto-mysteries catalogue (public posts)',
    'src/catalog_reddit_comments.jsonl': 'their comments', 'src/catalog_post_ids.json': 'post ids',
    'src/catalog_blog_pelling.jsonl': 'Cipher Mysteries posts matched by the catalogue',
    'src/catalog_blog_klausis.jsonl': 'Klausis Krypto Kolumne posts matched by the catalogue',
    'src/commons_imageinfo.json': 'Wikimedia Commons metadata (authors, licences) for the images',
    'src/commons_search_somerton.json': 'Commons search results', 'src/commons_search_tamam.json': 'Commons search results',
    'src/blogs/': 'Pelling posts (WordPress JSON + text) and blog search results',
    'src/horses/': 'Wikipedia wikitext of race-winner lists', 'src/reddit/': 'Arctic Shift post/comment/author dumps',
    'src/rubaiyat/': 'PG #246 and Wikisource editions 2&ndash;4', 'src/stations/': 'Wikidata query result: Adelaide-area stations',
    'src/web/': 'Abbott wiki pages, Rehling, Cipher Foundation, Wikipedia, Cramer, Tracey, OriginNeuralAI (HTML + text)',
}


def fsize(n):
    return '%d B' % n if n < 1024 else ('%.0f KB' % (n / 1024) if n < 1048576 else '%.1f MB' % (n / 1048576))


def files_list():
    rows = []
    for top in ('img', 'work', 'results', 'src'):
        d = os.path.join(ROOT, top)
        for dp, dn, fn in os.walk(d):
            dn[:] = sorted(x for x in dn if x != '__pycache__')
            rel = os.path.relpath(dp, ROOT)
            if top == 'src' and rel.count(os.sep) >= 1:
                n = sum(len(f) for _, _, f in os.walk(dp))
                rows.append(['<code>%s/</code>' % E(rel), '%d files' % n, DESC.get(rel + '/', '')])
                dn[:] = []
                continue
            for f in sorted(fn):
                if f.startswith('.'):
                    continue
                p = os.path.join(rel, f)
                sz = os.path.getsize(os.path.join(ROOT, p))
                rows.append(['<a href="%s"><code>%s</code></a>' % (E(p), E(p)), fsize(sz), DESC.get(p, '')])
    return table(['file', 'size', 'what it is'], rows)


# ----------------------------------------------------------------------------- page
TEMPLATE = open(os.path.join(HERE, 'report_template.html'), encoding='utf-8').read()
repl = {
    '@@TRANSCRIPTION_TABLE@@': transcription_table,
    '@@KEY_TABLE@@': key_table,
    '@@ABSENT@@': ', '.join(absent),
    '@@STATSA_TABLE@@': statsA_table,
    '@@STATSA_VAR_TABLE@@': statsA_var_table,
    '@@STATSB_TABLE@@': statsB_table,
    '@@IC_TABLE@@': ic_table,
    '@@IC_CODE@@': '%.4f' % ic['code'],
    '@@C_R@@': '%.2f' % C['r_code_vs_English_initials'],
    '@@C_P@@': '%.4f' % C['p_value'],
    '@@C_REAL@@': '%.2f' % C['real_initialisms_mean_r'],
    '@@C_MONO@@': '%.3f' % C['mono_initialisms_mean_r'],
    '@@C_MONO_GE@@': '%.1f' % (100 * C['mono_frac_ge_code']),
    '@@C_REAL_BELOW@@': '%.0f' % (100 * C['real_frac_below_code']),
    '@@STATSD_TABLE@@': statsD_table,
    '@@E_P7@@': '%.4f' % Ecol['p_A_in_col7'], '@@E_PANYA@@': '%.4f' % Ecol['p_any_A_column'],
    '@@E_PANY@@': '%.4f' % Ecol['p_any_letter_column'],
    '@@F_VM@@': '%.1f' % (100 * F['verse_line_initial_M']), '@@F_VW@@': '%.1f' % (100 * F['verse_line_initial_W']),
    '@@F_VN@@': '%.1f' % (100 * F['verse_line_initial_N']), '@@F_WM@@': '%.1f' % (100 * F['word_initial_M']),
    '@@F_WW@@': '%.1f' % (100 * F['word_initial_W']), '@@F_WN@@': '%.1f' % (100 * F['word_initial_N']),
    '@@NBOOKS@@': '{:,}'.format(tot['books']), '@@NWORDS@@': '{:,}'.format(tot['words']),
    '@@SCAN_EXACT_TABLE@@': scan_exact_table,
    '@@SCAN_PERM_TABLE@@': scan_perm_table,
    '@@NEARMISS_TABLE@@': nearmiss_table,
    '@@L2X@@': str(indep['L2x']['0']['observed']), '@@L2X_EXP@@': '%.0f' % indep['L2x']['0']['expected'],
    '@@RUB_TABLE@@': rub_table,
    '@@CIPH_SUMMARY@@': ciph_summary,
    '@@RK_TABLE@@': rk_table,
    '@@VIG_TABLE@@': vig_table,
    '@@RAIL_TABLE@@': rail_table,
    '@@RAIL_N@@': str(rail['n_stations']),
    '@@BACKR_TABLE@@': backr_table,
    '@@SS_WORDS_BIG@@': SS['total_words_big'], '@@SS_NCORP@@': str(SS['n_corpora']),
    '@@SS_CODEBEST@@': '%d' % SS['code_best'], '@@SS_EXACT_SENTENCE@@': SS['exact_sentence'], '@@SS_SHUFMIN@@': '%d' % SS['shuf_min'], '@@SS_SHUFMAX@@': '%d' % SS['shuf_max'],
    '@@SS_WORDS@@': '{:,}'.format(SS['total_words']), '@@SS_DOCS@@': '{:,}'.format(SS['total_docs']),
    '@@SS_CORPUS_TABLE@@': SS['corpus_table'], '@@SS_NULL_TABLE@@': SS['null_table'],
    '@@SS_NUNIQUE@@': '{:,}'.format(SS['n_unique']), '@@SS_TOPN@@': str(SS['top_n']), '@@SS_HITS_TABLE@@': SS['hits_table'],
    '@@SS_NULL_SENTENCE@@': SS['null_sentence'],
    '@@SS_NREST@@': '{:,}'.format(SS['n_rest']), '@@SS_REST_TABLE@@': SS['rest_table'],
    '@@SS_NABOUT@@': str(SS['n_about']), '@@SS_ABOUT_TABLE@@': SS['about_table'],
    '@@FILES@@': files_list(),
    '@@DATA_JS@@': data_js,
}
out = TEMPLATE
for k, v in repl.items():
    out = out.replace(k, v)
left = re.findall(r'@@[A-Z0-9_]+@@', out)
assert not left, left
assert '{{' not in out and '{%' not in out, 'Liquid-unsafe sequence'
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(out)
print('index.html', len(out))
