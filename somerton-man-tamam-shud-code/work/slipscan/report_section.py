"""HTML pieces for the report section "Longest word-initial runs in large corpora" (slipscan results).
Used by ../build_report.py:  from slipscan.report_section import section
Reads ../../results/slipscan_summary.json and slipscan_hits.json."""
import html, json, os, re, urllib.parse

E = html.escape
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, '..', '..', 'results')
LINES = {1: 'MRGOABABD', 2: 'MLIAOI', 3: 'MTBIMPANETP', 4: 'MLIABOAIAQC', 5: 'ITTMTSAMSTGAB'}


def table(head, rows, cls=''):
    h = ''.join('<th>%s</th>' % c for c in head)
    b = ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % c for c in r) for r in rows)
    return '<table class="%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (cls, h, b)


def big(n):
    return '%.2f billion' % (n / 1e9) if n >= 1e9 else ('%.0f million' % (n / 1e6) if n >= 1e6 else '{:,}'.format(n))


def code_cell(r):
    """The stretch of the code used, line breaks as ' / ', missing letters struck, wrong letters marked."""
    out, last_line = [], None
    for a in r['align']:
        if a['op'] == 'extra':
            continue
        if last_line is not None and a['line'] != last_line:
            out.append('<span class="lb">/</span>')
        last_line = a['line']
        alts = a['code'].strip('[]')
        c = alts if len(alts) == 1 else '[' + '/'.join(alts) + ']'
        if a['op'] == 'match' and len(alts) > 1:     # disputed glyph: show the reading that matched
            out.append('<b class="ok amb" title="disputed glyph: %s">%s</b>' % (' or '.join(alts), E(a['ini'])))
        elif a['op'] == 'match':
            out.append('<b class="ok">%s</b>' % E(c))
        elif a['op'] == 'wrong':
            out.append('<b class="bad" title="wrong letter">%s</b>' % E(c))
        else:
            out.append('<b class="miss" title="no word for this letter">%s</b>' % E(c))
    return '<span class="mono">%s</span>' % ''.join(out)


def words_cell(r):
    out = []
    for a in r['align']:
        w = a['word']
        if a['op'] == 'match':
            out.append('<b class="ok">%s</b>%s' % (E(w[0]), E(w[1:])))
        elif a['op'] == 'wrong':
            out.append('<span class="wrongw" title="initial %s, code has %s"><b class="bad">%s</b>%s</span>'
                       % (E(a['ini']), E(a['code']), E(w[0]), E(w[1:])))
        elif a['op'] == 'extra':
            out.append('<span class="extraw" title="extra word (no code letter)">%s</span>' % E(w))
        else:
            out.append('<span class="missw" title="code letter %s has no word">&#8248;</span>' % E(a['code']))
    return ' '.join(out)


def slips_cell(r):
    s = r['slips']; parts = []
    if s['wrong']: parts.append('%d wrong' % s['wrong'])
    if s['extra']: parts.append('%d extra' % s['extra'])
    if s['missing']: parts.append('%d missing' % s['missing'])
    return ', '.join(parts) or '&ndash;'


def source_html(s):
    c, d = s['corpus'], s.get('doc', '')
    if s.get('pg'):
        t = s.get('title') or '?'
        t = re.sub(r'\s*\$[a-z]\s*', ': ', t)
        a = s.get('author') or ''
        return '%s<i>%s</i> (<a href="https://www.gutenberg.org/ebooks/%s">PG %s</a>)%s' % (
            (E(a) + ', ') if a else '', E(t), s['pg'], s['pg'],
            '' if c.startswith('Project Gutenberg') else ' &middot; ' + E(c))
    if c.startswith('Wikipedia'):
        return 'Wikipedia: <a href="https://en.wikipedia.org/wiki/%s">%s</a>%s' % (
            urllib.parse.quote(d.replace(' ', '_')), E(d), ' (2017 dump)' if '2017' in c else '')
    if c.startswith('AO3'):
        m = re.match(r'AO3 (\d+): (.*)', d)
        if m:
            return 'AO3: <a href="https://archiveofourown.org/works/%s"><i>%s</i></a>' % (m.group(1), E(m.group(2)))
    if c.startswith('Genius'):
        return 'Lyrics: %s' % E(d)
    if c.startswith('OpenSubtitles'):
        return 'OpenSubtitles 2018, %s <span class="small">(film not identified)</span>' % E(d)
    if c.startswith('Bibles'):
        return 'Bible: %s' % E(d)
    if c.startswith('Reddit'):
        return 'Reddit comment %s' % E(d)
    return '%s: %s' % (E(c), E(d))


def also_html(r):
    if not r['also']:
        return ''
    n = len(r['also'])
    if all(s['corpus'] == r['src']['corpus'] for s in r['also']) and (r['src']['corpus'].startswith('OpenSubtitles') or n > 2):
        return '<br><span class="small">+ %d more document%s in the same corpus</span>' % (n, 's' if n > 1 else '')
    first = '; '.join(source_html(s) for s in r['also'][:2])
    return '<br><span class="small">also in %s%s</span>' % (first, (' and %d more' % (n - 2)) if n > 2 else '')


def hits_table(rows, start=1):
    out = []
    for i, r in enumerate(rows, start):
        out.append(['%d' % i, '<b>%d</b>' % r['score'], '%d' % r['M'], slips_cell(r), '%d / %d' % (r['L'], r['W']),
                    code_cell(r), words_cell(r), source_html(r['src']) + also_html(r)])
    return table(['#', 'score', 'letters matched', 'slips', 'code span / words', 'code letters (line breaks /)', 'words (matched initial green)', 'source'],
                 out, 'num hits')


def section(top_n=150):
    S = json.load(open(os.path.join(R, 'slipscan_summary.json')))
    H = json.load(open(os.path.join(R, 'slipscan_hits.json')))
    P = S['patterns']; shuf = sorted(p for p in P if p.startswith('shuf'))
    code = P['code']
    shuf_best = [P[p]['best_score'] for p in shuf]
    # corpus table
    crow = []
    for c, v in sorted(S['corpora'].items(), key=lambda kv: -kv[1]['words']):
        pc = S['per_corpus'].get(c, {})
        cb = pc.get('code', {}).get('best_score', 0)
        sb = max([pc.get(p, {}).get('best_score', 0) for p in shuf] or [0])
        crow.append([E(c), '{:,}'.format(v['docs']), '{:,}'.format(v['words']), '%d' % cb if cb else '&lt; 8', '%d' % sb if sb else '&lt; 8'])
    crow.append(['<b>total</b>', '<b>{:,}</b>'.format(S['total_docs']), '<b>{:,}</b>'.format(S['total_words']),
                 '<b>%d</b>' % code['best_score'], '<b>%d</b>' % max(shuf_best)])
    corpus_table = table(['corpus', 'documents', 'words', 'best score: code', 'best score: 7 shuffled codes'], crow, 'num')
    # null table
    nrow = []
    for p in ['code'] + shuf:
        v = P[p]; ca = v['clusters_at_least']
        nrow.append(['<b>the code</b>' if p == 'code' else p, '%d' % v['best_score'],
                     ca.get('10', 0), ca.get('11', 0), ca.get('12', 0), ca.get('13', 0)] +
                    ['%d' % x for x in v['bestM_by_slips']])
    null_table = table(['code version', 'best score', 'matches scoring &ge; 10', '&ge; 11', '&ge; 12', '&ge; 13',
                        'longest exact run', 'most letters, 1 slip', '2 slips', '3 slips'], nrow, 'num')
    c10 = code['clusters_at_least'].get('10', 0); s10 = sorted(P[p]['clusters_at_least'].get('10', 0) for p in shuf)
    below = sum(1 for x in s10 if x < c10)
    med = s10[len(s10) // 2]
    if below >= len(s10) - 1:
        how = ('the code has more runs scoring 10 or more than %s of the 7 shuffles. A slight excess would be expected'
               ' and would not point to a source.' % ('all' if below == len(s10) else 'six'))
    elif c10 > med:
        how = ('the code has slightly more runs scoring 10 or more than the typical shuffle. A slight excess would be'
               ' expected and would not point to a source.')
    elif c10 == med:
        how = ('the code does exactly as well as the typical shuffle. Even a slight excess would have been expected'
               ' and would not have pointed to a source.')
    else:
        how = ('the code has fewer runs scoring 10 or more than the typical shuffle. Even a slight excess would have'
               ' been expected and would not have pointed to a source.')
    null_sentence = ('The real code gets %d runs scoring 10 or more; the shuffles get %d&ndash;%d (median %d). So %s'
                     % (c10, s10[0], s10[-1], med, how))
    # exact (slip-free) runs: does any ranked run copy a whole line (1, 3, 4 or 5) verbatim?
    span = {1: (0, 8), 3: (15, 25), 4: (26, 36), 5: (37, 49)}   # code positions, as in make_patterns.py
    full = [ln for r in H['top'] if r['e'] == 0 for ln, (a, b) in span.items()
            if ln in r['lines'] and r['j0'] <= a and r['j1'] - 1 >= b]
    ex_code = code['bestM_by_slips'][0]; ex_shuf = [P[p]['bestM_by_slips'][0] for p in shuf]
    if full:
        exact_sentence = ('<b>a run copies line %s exactly</b>; see the ranked list.'
                          % ', '.join(str(x) for x in sorted(set(full))))
    elif all(x == ex_code for x in ex_shuf):
        exact_sentence = ('<b>no run copies a whole line exactly. The longest exact run is %d letters, for the code and'
                          ' for every shuffle alike.</b>' % ex_code)
    else:
        exact_sentence = ('<b>no run copies a whole line exactly. The longest exact run is %d letters (shuffles: %d&ndash;%d).</b>'
                          % (ex_code, min(ex_shuf), max(ex_shuf)))
    rank = 1 + sum(1 for b in shuf_best if b > code['best_score'])
    ties = sum(1 for b in shuf_best if b == code['best_score'])
    top = H['top'][:top_n]
    rest = H.get('all_compact', [])[top_n:]
    crow = []
    for i, c in enumerate(rest, top_n + 1):
        sl = c['slips']; st = ', '.join(x for x in ['%d wrong' % sl['wrong'] if sl['wrong'] else '', '%d extra' % sl['extra'] if sl['extra'] else '',
                                                    '%d missing' % sl['missing'] if sl['missing'] else ''] if x) or '&ndash;'
        crow.append(['%d' % i, '%d' % c['score'], '%d' % c['M'], st, '<span class="mono">%s</span>' % E(c['code']), E(c['words']),
                     E(c['source']) + (' <span class="small">(+%d)</span>' % c['also'] if c['also'] else '')])
    rest_table = table(['#', 'score', 'matched', 'slips', 'code letters (lower case = slip)', 'words (*wrong*, (extra), ^missing)', 'source'], crow, 'num compact')
    about = H.get('about_case', [])
    return dict(null_sentence=null_sentence, exact_sentence=exact_sentence, n_corpora=len(S['corpora']), corpus_table=corpus_table, rest_table=rest_table, n_rest=len(rest), null_table=null_table, hits_table=hits_table(top),
                about_table=hits_table(about[:25]) if about else '<p>None.</p>', n_about=H.get('n_about', 0),
                total_words=S['total_words'], total_words_big=big(S['total_words']), total_docs=S['total_docs'],
                n_unique=H['n'], top_n=len(top), code_best=code['best_score'], shuf_best=shuf_best,
                shuf_max=max(shuf_best), shuf_min=min(shuf_best), rank=rank, ties=ties,
                code_bestM=code['bestM_by_slips'], best=H['top'][0] if H['top'] else None)
