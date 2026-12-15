"""Aggregate slipscan outputs into ranked, de-duplicated matches and null-control statistics.
Usage: python3 aggregate.py PATTERNS OUT_DIR [OUT_DIR ...] --catalog pg_catalog.csv --results RESULTS_DIR [--top N]

For every pattern (the code and its within-line shuffles):
  * hits = cells reported by slipscan (score = matched letters - slips, ending on a match);
  * overlapping hits in the same document are merged into one cluster (best score kept).
For the real code each cluster is re-aligned exactly (which word matched which code letter, which slips),
and clusters with the same word sequence (e.g. one phrase in several editions) are merged.
Writes RESULTS_DIR/slipscan_hits.json and RESULTS_DIR/slipscan_summary.json."""
import argparse, collections, csv, glob, json, os, re, sys

ap = argparse.ArgumentParser()
ap.add_argument('patterns'); ap.add_argument('dirs', nargs='+')
ap.add_argument('--catalog'); ap.add_argument('--results', required=True); ap.add_argument('--top', type=int, default=300)
A = ap.parse_args()
K = 3

# ---------------- patterns ----------------
def load_patterns(fn):
    toks = open(fn).read().split(); i = 0; pats = {}
    while i < len(toks):
        assert toks[i] == 'P'; name, n = toks[i + 1], int(toks[i + 2]); i += 4
        pos = []
        for _ in range(n):
            m, ln, npred = int(toks[i]), int(toks[i + 1]), int(toks[i + 2]); preds = [int(x) for x in toks[i + 3:i + 3 + npred]]
            i += 3 + npred
            pos.append(dict(letters=''.join(chr(65 + b) for b in range(26) if m >> b & 1), line=ln, preds=preds))
        pats[name] = pos
    return pats
PATS = load_patterns(A.patterns)
CODE = PATS['code']

# ---------------- corpus labels ----------------
def corpus_of(fname, src):
    b = os.path.basename(fname)
    for pre, lab in [('wiki2017_', 'Wikipedia 2017 dump (share)'), ('wiki_', 'Wikipedia 2023'), ('pg_', 'Project Gutenberg (English)'),
                     ('subs_', 'OpenSubtitles 2018'), ('bco_', 'BookCorpusOpen'), ('lyr_', 'Genius lyrics'), ('ao3_', 'AO3 fan fiction'),
                     ('lang_', 'Gutenberg, 7 other languages'), ('bible_', 'Bibles (35 English translations)'), ('imsdb', 'Film scripts (IMSDb)'),
                     ('creepy', 'Creepypastas'), ('poetryfound', 'Poetry (Poetry Foundation)'), ('gpoetry', 'Poetry (Gutenberg poetry corpus)'),
                     ('bnc', 'British National Corpus'), ('books1', 'BookCorpus books1 (share)'), ('bcorig', 'BookCorpus 2015 sentences (share)'),
                     ('newsgroups', '20 Newsgroups'), ('reuters', 'Reuters-21578'), ('enron', 'Enron e-mail'), ('dnc', 'DNC e-mail leak'),
                     ('brown', 'Brown corpus'), ('clob', 'Crown/CLOB'), ('corpusdata', 'corpusdata.org samples (COCA/COHA/GloWbE...)'),
                     ('nltk', 'NLTK Genesis + Inaugural'), ('oanc', 'Open American National Corpus'), ('hobb', "Robin Hobb, Assassin's Apprentice"),
                     ('gutextra_dvd', 'Gutenberg DVD 2010 (texts not in the HF set)'),
                     ('gutextra_robot', 'Gutenberg robot harvest (texts not in HF or DVD)'),
                     ('gutextra_zk', 'Gutenberg texts from the zkdecrypto folders'), ('zodiaccorpus', 'Zodiac letters corpus'),
                     ('reddit_2015', 'Reddit comments, January 2015'), ('reddit_2010', 'Reddit comments, 2010')]:
        if b.startswith(pre): return lab
    return src

# ---------------- read outputs ----------------
hits = collections.defaultdict(list)          # pattern -> list of hit dicts
best = collections.defaultdict(lambda: collections.defaultdict(lambda: [0] * (K + 1)))   # corpus -> pattern -> bestM[e]
words = collections.Counter(); docs = collections.Counter()
files = []
for d in A.dirs:
    files += sorted(glob.glob(os.path.join(d, '*.tsv')))
for fn in files:
    corpus = None
    with open(fn, encoding='utf-8', errors='surrogateescape') as f:     # byte-exact: offsets are byte offsets
        for line in f:
            p = line.rstrip('\n').split('\t')
            if p[0] == 'H' and len(p) >= 12:
                hits[p[1]].append(dict(file=fn, score=float(p[2]), M=int(p[3]), e=int(p[4]), jend=int(p[5]), src=p[6], doc=p[7],
                                       w=int(p[8]), ini=p[9], offs=[int(x) for x in p[10].split(',')], snip=p[11],
                                       about=(len(p) > 12 and p[12] == '1')))
                if corpus is None: corpus = corpus_of(fn, p[6])
            elif p[0] == 'B':
                c = corpus or corpus_of(fn, '')
                b = best[c][p[1]]; b[int(p[2])] = max(b[int(p[2])], int(p[3]))
            elif p[0] == 'S':
                c = corpus or corpus_of(fn, ''); words[c] += int(p[2]); docs[c] += int(p[4])
    if corpus is None: corpus = corpus_of(fn, '')
for pat in hits:
    for h in hits[pat]: h['corpus'] = corpus_of(h['file'], h['src'])

# ---------------- cluster overlapping hits ----------------
def rank_key(h): return (-h['score'], h['e'], -h['M'])
def clusters(hl):
    by = collections.defaultdict(list)
    for h in hl: by[(h['file'], h['doc'])].append(h)
    out = []
    for key, L in by.items():
        L.sort(key=lambda h: h['w'])
        cur = None; cur_end = -1
        for h in L:
            st = h['w'] - (h['M'] + h['e']) + 1
            if cur is not None and st <= cur_end:
                if rank_key(h) < rank_key(cur): cur = h
                cur_end = max(cur_end, h['w'])
            else:
                if cur is not None: out.append(cur)
                cur = h; cur_end = h['w']
        if cur is not None: out.append(cur)
    return out
ABOUT = {pat: [h for h in hl if h.get('about')] for pat, hl in hits.items()}
CL = {pat: clusters([h for h in hl if not h.get('about')]) for pat, hl in hits.items()}
CL_ABOUT = clusters(ABOUT.get('code', []))

# ---------------- exact re-alignment for the real code ----------------
def realign(ini, jend, pos):
    """Best alignment ending with the last word matched to code position jend. Returns (M, e, ops) with
    ops = list of (op, word_index or None, code_pos or None), op in match/wrong/extra/missing."""
    n, m = len(ini), len(pos)
    NEG = None
    match = [[(c in pos[j]['letters']) for j in range(m)] for c in ini]
    # X[t][j][e] and Mm[t][j][e]: best M with exactly e slips; back pointers
    Mm = [[[NEG] * (K + 1) for _ in range(m)] for _ in range(n)]; X = [[[NEG] * (K + 1) for _ in range(m)] for _ in range(n)]
    bM = {}; bX = {}
    for t in range(n):
        for e in range(K + 1):
            for j in range(m):
                if match[t][j]:
                    v, bp = (1, None) if e == 0 else (NEG, None)
                    if t > 0:
                        for q in pos[j]['preds']:
                            x = X[t - 1][q][e]
                            if x is not None and (v is None or x + 1 > v): v, bp = x + 1, ('X', t - 1, q, e)
                    Mm[t][j][e] = v; bM[(t, j, e)] = ('match', bp)
                cand = [(Mm[t][j][e], ('M', t, j, e), 'self')]
                if e > 0:
                    if t > 0:
                        for q in pos[j]['preds']: cand.append((X[t - 1][q][e - 1], ('X', t - 1, q, e - 1), 'wrong'))
                        cand.append((X[t - 1][j][e - 1], ('X', t - 1, j, e - 1), 'extra'))
                    for q in pos[j]['preds']: cand.append((X[t][q][e - 1], ('X', t, q, e - 1), 'missing'))
                bestv, bestc = None, None
                for v, bp, op in cand:
                    if v is not None and (bestv is None or v > bestv): bestv, bestc = v, (op, bp)
                X[t][j][e] = bestv; bX[(t, j, e)] = bestc
        # missing ops chain within the same word across e (needs e order 0..K, handled since e loop is outer)
    t = n - 1; cands = [(Mm[t][jend][e] - e, -e, e) for e in range(K + 1) if Mm[t][jend][e] is not None]
    if not cands: return None
    sc, _, e = max(cands)
    ops = []; state = ('M', t, jend, e)
    while state is not None:
        kind, t, j, e = state
        if kind == 'M':
            op, bp = bM[(t, j, e)]; ops.append(('match', t, j)); state = bp
        else:
            op, bp = bX[(t, j, e)]
            if op == 'self': state = bp; continue
            if op == 'wrong': ops.append(('wrong', t, j))
            elif op == 'extra': ops.append(('extra', t, None))
            elif op == 'missing': ops.append(('missing', None, j))
            state = bp
    ops.reverse()
    Mv = sum(1 for o in ops if o[0] == 'match'); ev = len(ops) - Mv
    return Mv, ev, ops

WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*")
def word_at(snip, off):
    b = snip.encode('utf-8', 'surrogateescape')[off:off + 80].decode('utf-8', 'replace')
    m = WORD.match(b)
    return m.group(0) if m else (b[:1] or '?')

def code_label(j):
    return CODE[j]['letters'] if len(CODE[j]['letters']) == 1 else '[' + CODE[j]['letters'] + ']'

# PG catalogue for titles
cat = {}
if A.catalog and os.path.exists(A.catalog):
    with open(A.catalog, encoding='utf-8', errors='replace') as f:
        for r in csv.DictReader(f):
            cat[r['Text#']] = (r['Title'].split('\n')[0].strip(), r['Authors'])
def author_short(a):
    a = re.sub(r',\s*\d{3,4}\??-\d{0,4}\??|\[.*?\]|\(.*?\)', '', a or '').split(';')[0].strip(' ,')
    if ',' in a: last, first = [x.strip() for x in a.split(',', 1)]; a = f"{first} {last}".strip()
    return a

def source_info(h):
    src, doc = h['src'], h['doc']
    info = dict(corpus=h['corpus'], doc=doc)
    m = re.match(r'PG (\d+)', doc)
    if m and src.lower().startswith('gutenberg'):
        t, a = cat.get(m.group(1), ('', ''))
        info.update(pg=m.group(1), title=t, author=author_short(a))
    return info

def build(clist):
  real = []
  for h in clist:
      r = realign(h['ini'], h['jend'], CODE)
      if r is None: continue
      Mv, ev, ops = r
      widx = [o[1] for o in ops if o[1] is not None]
      w0, w1 = min(widx), max(widx)
      wl = [word_at(h['snip'], h['offs'][k]) for k in range(len(h['offs']))]
      jpos = [o[2] for o in ops if o[2] is not None]
      j0, j1 = min(jpos), max(jpos)
      # code substring along the path actually used (struck line / O only if used)
      path = []
      for o in ops:
          if o[2] is not None and (not path or path[-1] != o[2]): path.append(o[2])
      lines_used = sorted(set(CODE[j]['line'] for j in path))
      al = []
      for op, t, j in ops:
          al.append(dict(op=op, word=wl[t] if t is not None else None, ini=h['ini'][t] if t is not None else None,
                         code=code_label(j) if j is not None else None, line=CODE[j]['line'] if j is not None else None, j=j))
      before = ' '.join(wl[max(0, w0 - 3):w0])
      words_span = wl[w0:w1 + 1]
      key = ' '.join(x.lower() for x in words_span)
      real.append(dict(score=Mv - ev, M=Mv, e=ev, W=w1 - w0 + 1, L=len(path), j0=j0, j1=j1, lines=lines_used,
                       slips=dict(wrong=sum(o[0] == 'wrong' for o in ops), extra=sum(o[0] == 'extra' for o in ops),
                                  missing=sum(o[0] == 'missing' for o in ops)),
                       align=al, words=' '.join(words_span), before=before, key=key, src=source_info(h)))
  return real
def rank_merge(real):
    real.sort(key=lambda r: (-r['score'], r['e'], -r['M'], r['key']))
    merged = collections.OrderedDict()
    for r in real:
        k = (r['key'], r['j0'], r['j1'])
        if k in merged:
            merged[k]['also'].append(r['src'])
        else:
            r['also'] = []; merged[k] = r
    return list(merged.values())
ranked = rank_merge(build(CL.get('code', [])))
about_ranked = rank_merge(build(CL_ABOUT))

# ---------------- null statistics ----------------
pats = sorted(PATS)
def score_hist(cl):
    c = collections.Counter(int(h['score']) for h in cl)
    return {s: sum(v for k, v in c.items() if k >= s) for s in range(8, 25)}
summary = dict(
    corpora={c: dict(words=words[c], docs=docs[c]) for c in sorted(words, key=lambda c: -words[c])},
    total_words=sum(words.values()), total_docs=sum(docs.values()),
    patterns={p: dict(best_score=max([h['score'] for h in CL.get(p, [])] or [0]),
                      clusters_at_least=score_hist(CL.get(p, [])),
                      bestM_by_slips=[max([h['M'] for h in hits.get(p, []) if not h.get('about') and h['e'] == e] or [0]) for e in range(K + 1)],
                      bestM_upto_slips_all_docs=[max(best[c][p][e] for c in best) if best else 0 for e in range(K + 1)]) for p in pats},
    per_corpus={c: {p: dict(best_score=max([h['score'] for h in CL.get(p, []) if h['corpus'] == c] or [0]),
                            n10=sum(1 for h in CL.get(p, []) if h['corpus'] == c and h['score'] >= 10))
                    for p in pats} for c in words},
    n_clusters_code=len(CL.get('code', [])), n_unique_code=len(ranked),
)
os.makedirs(A.results, exist_ok=True)
def plain_code(r):
    out, last = [], None
    for a in r['align']:
        if a['op'] == 'extra': continue
        if last is not None and a['line'] != last: out.append('/')
        last = a['line']; alts = a['code'].strip('[]')
        c = a['ini'] if (a['op'] == 'match' and len(alts) > 1) else (alts if len(alts) == 1 else '[' + alts + ']')
        out.append(c if a['op'] == 'match' else c.lower())
    return ''.join(out)
def plain_words(r):
    out = []
    for a in r['align']:
        if a['op'] == 'match': out.append(a['word'])
        elif a['op'] == 'wrong': out.append('*' + a['word'] + '*')
        elif a['op'] == 'extra': out.append('(' + a['word'] + ')')
        else: out.append('^' + a['code'].strip('[]')[0])
    return ' '.join(out)
def plain_source(src):
    if src.get('pg'): return f"{src.get('author') or ''}{', ' if src.get('author') else ''}{src.get('title') or ''} (PG {src['pg']})"
    return f"{src['corpus']}: {src['doc']}"
compact = [dict(score=r['score'], M=r['M'], e=r['e'], slips=r['slips'], L=r['L'], W=r['W'], code=plain_code(r), words=plain_words(r),
                corpus=r['src']['corpus'], source=plain_source(r['src']), also=len(r['also'])) for r in ranked]
with open(os.path.join(A.results, 'slipscan_all.tsv'), 'w', encoding='utf-8') as f:
    f.write('rank\tscore\tletters_matched\tslips\twrong\textra\tmissing\tcode_span\twords_span\tcode_letters\twords\tcorpus\tsource\tsame_words_in_n_more_docs\n')
    for i, c in enumerate(compact, 1):
        f.write('\t'.join(str(x) for x in [i, c['score'], c['M'], c['e'], c['slips']['wrong'], c['slips']['extra'], c['slips']['missing'],
                                           c['L'], c['W'], c['code'], c['words'], c['corpus'], c['source'], c['also']]) + '\n')
json.dump(dict(top=ranked[:A.top], n=len(ranked), about_case=about_ranked[:60], n_about=len(about_ranked), all_compact=compact), open(os.path.join(A.results, 'slipscan_hits.json'), 'w'), indent=1, ensure_ascii=False)
json.dump(summary, open(os.path.join(A.results, 'slipscan_summary.json'), 'w'), indent=1)
print('files', len(files), 'words', summary['total_words'], 'clusters(code)', summary['n_clusters_code'], 'unique', len(ranked))
for p in pats:
    s = summary['patterns'][p]
    print(f"{p:7s} best {s['best_score']:5.1f}  bestM by slips {s['bestM_by_slips']}  clusters>=10: {s['clusters_at_least'].get(10)} >=11: {s['clusters_at_least'].get(11)} >=12: {s['clusters_at_least'].get(12)}")
for r in ranked[:15]:
    print(f"{r['score']:4.0f} M={r['M']:2d} e={r['e']} W={r['W']:2d} L={r['L']:2d} lines={r['lines']} {r['src']['corpus']} | {r['src'].get('pg','')}")
