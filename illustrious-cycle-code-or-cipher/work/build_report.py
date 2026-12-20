#!/usr/bin/env python3
"""Build index.html (report, photo visualizer, key tables, encoder/decoder) and the results/*.txt files.

Inputs: work/transcription_v1.txt, work/alignment.json (from plain_align.py), work/glyph_boxes.json
(from segment2.py), img/glyph_sprite.png (from make_sprite.py), results/key.json, results/solver_summary.json.
Run from the project folder:  /opt/homebrew/bin/python3.11 work/build_report.py
The writer's Discord handle (last 10 glyphs) is shown as OP confirmed it in a later comment (Addmill444 = ADDMILL444);
context alone allows 162 strings, and each glyph's most common letter would give ADANINN444."""
import itertools
import json, html
from collections import defaultdict, Counter

W, H = 321, 1306
POST = "https://www.reddit.com/r/ciphers/comments/1ynvm1i/i_dont_even_know_if_this_a_code_or_a_cipher_but/"
USER = "https://www.reddit.com/user/Illustrious-Cycle341/"
esc = html.escape

src = [l.strip() for l in open('work/transcription_v1.txt').read().splitlines() if l.strip() and not l.startswith('#')]
rows = json.load(open('work/alignment.json'))
boxes = json.load(open('work/glyph_boxes.json'))
key = json.load(open('results/key.json'))
solv = json.load(open('results/solver_summary.json'))

ANCH = {1: [(120, 267), (320, 263), (520, 263), (720, 263), (920, 270), (1120, 280), (1200, 285), (1253, 290), (1306, 292)],
        2: [(120, 218), (320, 218), (520, 220), (720, 223), (920, 230), (1120, 243), (1200, 247), (1253, 250), (1306, 252)],
        3: [(120, 170), (320, 170), (520, 173), (720, 180), (920, 187), (1120, 193), (1200, 198), (1253, 203), (1306, 205)],
        4: [(120, 115), (320, 120), (520, 122), (720, 130), (920, 140), (1120, 147), (1200, 155), (1253, 163), (1306, 166)],
        5: [(120, 73), (320, 78), (520, 80), (720, 88), (920, 95), (1060, 98), (1150, 114), (1253, 127), (1306, 130)],
        6: [(120, 40), (320, 42), (520, 47), (720, 55), (920, 62), (1120, 72), (1200, 80), (1253, 90), (1306, 93)]}

NAMES = {'W': 'W', 'A': 'Δ', 'v': '∇', 'C': '⊏', 'U': '⊔', 'J': '⊐', 'Y': '⩔ (V with a centre stroke)', '9': '9 (a mirrored P)',
         '*': '✱ (asterisk)', 'R': 'Я', '.': 'small tick or dot', '/': '/', '\\': '\\', 'D': '◇', 'E': '∃', 'H': 'H',
         'I': 'I (with serifs)', '=': '= (two bars)', 'T': 'T', 't': '⊥', 'q': '□', 'P': '□ with a long top bar',
         'Z': 'angular S / 5', 'O': 'O', 'X': 'X', '-': '— (one bar)', '|': '| (one upright)', 'S': 'S', 'L': '⅃',
         '7': '7 (┐)', 'y': 'sideways Y', 'K': '⊗', 'Q': 'Θ', '+': '+ (cross)', 'V': 'V', 'B': '⊟', 'b': 'filled box',
         'x': '⊠', '#': '#', '4': '4 (digit)', 'G': 'ligature: H-like stroke + Δ'}

def interp(y, pts):
    for (y0, x0), (y1, x1) in zip(pts, pts[1:]):
        if y0 <= y <= y1:
            return x0 + (x1 - x0) * (y - y0) / (y1 - y0)
    return pts[0][1] if y < pts[0][0] else pts[-1][1]

# ---------------------------------------------------------------- glyph records (reading order)
G = []
for c in range(1, 7):
    bx = boxes[str(c)][::-1]                      # bottom -> top = reading order
    rev = src[c - 1][::-1]
    gaps, n = set(), 0
    for ch in rev:
        if ch == ' ':
            gaps.add(n - 1)
        else:
            n += 1
    colrows = [r for r in rows if r[0] == c]
    assert len(colrows) == len(bx) == n
    for (cc, i, code, p, h), b in zip(colrows, bx):
        assert b[4] == code
        G.append(dict(k=len(G), c=c, i=i, n=n, code=code, b=b[:4], p=p, h=h, gap=i in gaps))
N = len(G)
for g in G:
    if g['gap'] and g['i'] == g['n'] - 1:
        g['gap'] = False

inst = defaultdict(list)
for g in G:
    inst[g['code']].append(g['k'])
g2l = {c: sorted(v.items(), key=lambda x: -x[1]) for c, v in key['glyph_to_letters'].items()}
g2l['4'] = [('4', 3)]
l2g = {l: sorted(v.items(), key=lambda x: -x[1]) for l, v in key['letter_to_glyphs'].items()}
unclear = Counter(g['code'] for g in G if g['p'] == '?')
amb = {c: 1 for c, v in g2l.items() if len(v) > 1}

def disp(g):
    return g['p']

def column_text(c):
    return ''.join(g['p'] + (' ' if g['gap'] else '') for g in G if g['c'] == c).strip()

COLTEXT = {c: column_text(c) for c in range(1, 7)}

# the Discord handle: per-glyph options and how many strings the key allows
HG = [g for g in G if g['h']]
HOPTS = [[l for l, _ in g2l[g['code']]] for g in HG]
HANDLE = ''.join(g['p'] for g in HG)
HCOUNT = 1
for o in HOPTS:
    HCOUNT *= len(o)
HPATTERN = ''.join(o[0] if len(o) == 1 else '[' + '/'.join(o) + ']' for o in HOPTS)
HTOP = ''.join(o[0] for o in HOPTS)   # each glyph's most common letter: the reading before OP's comment
assert all(ch in o for ch, o in zip(HANDLE, HOPTS))   # OP's handle is one of the strings the key allows
assert HANDLE == 'ADDMILL444' and HTOP == 'ADANINN444' and HCOUNT == 162
NORMAL = ("I don’t know what to write. Hi, I’m Norman. People call me Soviet Norman. Do you know why? "
          "Well, yes: I was a leader, a me?er [member] of a school organisation called A?SUCAO-PEC (probably “ABSUCAO…”): "
          "All British Students Unity and Commonwealth Associative Organisation. It is a political school organisation. "
          "If you’re interested, please contact my Discord, that is Addmill444 (handle confirmed by the poster).")

# ---------------------------------------------------------------- text results
with open('results/plaintext.txt', 'w') as f:
    f.write('Plaintext of the r/ciphers 1ynvm1i glyph note, read column by column (each column bottom -> top,\n'
            'right-most column first). Word breaks = the writer\'s own gaps. ? = unclear glyph.\n'
            'The last ten glyphs are the writer\'s Discord handle. The poster later confirmed it in a comment: Addmill444.\n'
            'Context alone cannot fix those letters: the glyphs allow %d strings, %s;\n'
            'each glyph\'s most common letter would give %s.\n\n' % (HCOUNT, HPATTERN, HTOP))
    for c in range(1, 7):
        f.write('C%d  %s\n' % (c, COLTEXT[c]))
    f.write('\nRead as English:\n' + NORMAL + '\n')
with open('results/interlinear.txt', 'w') as f:
    f.write('Reading-order transcription (codes as in work/transcription_v1.txt) with the letter under each glyph.\n'
            'G = ligature glyph read GA; ? = unclear; the last 10 glyphs of C6 are the Discord handle, as the poster confirmed it (Addmill444).\n\n')
    for c in range(1, 7):
        cg = [g for g in G if g['c'] == c]
        top, bot = '', ''
        for g in cg:
            lab = disp(g)
            wdt = max(len(lab), 1)
            top += g['code'].ljust(wdt) + ' '
            bot += lab.ljust(wdt) + ' '
            if g['gap']:
                top += ' | '
                bot += ' | '
        f.write('C%d\n  %s\n  %s\n\n' % (c, top.rstrip(), bot.rstrip()))


# ---------------------------------------------------------------- arrows (reading direction per column)
arrows = []
for c in range(1, 7):
    cb = boxes[str(c)]
    ybot, ytop = max(b[1] for b in cb) + 4, min(b[0] for b in cb) - 4
    ys = [ybot - (ybot - ytop) * t / 14 for t in range(15)]
    pts = ' '.join('%.1f,%.1f' % (interp(y, ANCH[c]) + 19, y) for y in ys)
    lx, ly = interp(ybot, ANCH[c]) + 19, min(ybot + 9, H - 9)
    arrows.append((c, pts, lx, ly))
svg = ['<svg id="arrows" viewBox="0 0 %d %d" aria-hidden="true">' % (W, H),
       '<defs><marker id="ah" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
       '<path d="M0,0 L10,5 L0,10 z" fill="#e8590c"/></marker></defs>']
for c, pts, lx, ly in arrows:
    svg.append('<polyline points="%s" class="arw" marker-end="url(#ah)"/>' % pts)
    svg.append('<circle cx="%.1f" cy="%.1f" r="8" class="lbc"/><text x="%.1f" y="%.1f" class="lbt">%d</text>' % (lx, ly, lx, ly + 3.6, c))
svg.append('</svg>')
SVG = ''.join(svg)

# ---------------------------------------------------------------- static HTML helpers
def spst(k, s):
    return 'width:%dpx;height:%dpx;background-size:%dpx auto;background-position:-%dpx -%dpx' % (s, s, 24 * s, (k % 24) * s, (k // 24) * s)

def sp(k, s=34, title=''):
    t = ' title="%s"' % esc(title) if title else ''
    return '<span class="sp" style="%s"%s></span>' % (spst(k, s), t)

def lettfmt(lst):
    return ', '.join('<b>%s</b>&thinsp;×%d' % (esc(l), n) for l, n in lst)

def glyph_examples(code, m=4):
    ks = [k for k in inst[code] if not G[k]['h']] or inst[code]
    step = max(1, len(ks) // m)
    return ''.join(sp(k, 34, 'C%d glyph %d' % (G[k]['c'], G[k]['i'] + 1)) for k in ks[::step][:m])

# glyph -> letter table
def sortkey(code):
    first = g2l[code][0][0]
    if code == '4':
        return ('~', 0)
    return (first, -sum(n for _, n in g2l[code]))
grows = []
for code in sorted(g2l, key=sortkey):
    lst = g2l[code]
    total = sum(n for _, n in lst) + unclear.get(code, 0)
    extra = ''
    if unclear.get(code):
        extra = ' <span class="muted">+ %d unclear</span>' % unclear[code]
    if code == '4':
        reads = '<b>4</b>&thinsp;×3 <span class="muted">(digits, only in the handle)</span>'
    else:
        reads = lettfmt(lst) + extra
    cls = ' class="ambrow"' if len(lst) > 1 else ''
    grows.append('<tr%s><td class="gimg">%s</td><td class="gn"><code>%s</code></td><td>%s</td><td class="rd">%s</td><td class="n">%d</td></tr>'
                 % (cls, glyph_examples(code), esc(code), esc(NAMES.get(code, code)), reads, total))
GTABLE = '\n'.join(grows)

# letter -> glyph table
lrows = []
for L in [chr(i) for i in range(65, 91)] + ['GA']:
    if L in l2g:
        cells = ''.join('<span class="lg">%s<code>%s</code><span class="muted">×%d</span></span>'
                        % (sp([k for k in inst[c] if not G[k]['h']][0], 30), esc(c), n) for c, n in l2g[L])
        tot = sum(n for _, n in l2g[L])
        lrows.append('<tr><td class="L">%s</td><td>%s</td><td class="n">%d</td><td class="n">%d</td></tr>' % (L, cells, len(l2g[L]), tot))
    else:
        lrows.append('<tr class="unk"><td class="L">%s</td><td class="muted">not in the message</td><td class="n">0</td><td class="n">0</td></tr>' % L)
LTABLE = '\n'.join(lrows)

# interlinear
il = []
for c in range(1, 7):
    cg = [g for g in G if g['c'] == c]
    cells = []
    for g in cg:
        cls = 'cell' + (' hdl' if g['h'] else '') + (' unk' if g['p'] == '?' else '') + (' amb' if g['code'] in amb else '')
        cells.append('<span class="%s" data-k="%d">%s<code>%s</code><b>%s</b></span>' % (cls, g['k'], sp(g['k'], 32), esc(g['code']), esc(disp(g))))
        if g['gap']:
            cells.append('<span class="gapc"></span>')
    side = {1: 'right-most column', 6: 'left-most column'}.get(c, 'column %d from the right' % c)
    il.append('<div class="il"><div class="ilh"><b>C%d</b> · %s · %d glyphs · read bottom → top</div><div class="ilrow">%s</div></div>'
              % (c, side, len(cg), ''.join(cells)))
INTERLINEAR = '\n'.join(il)

# uncertain readings
def strip(c, i0, i1, mark=()):
    out = []
    for g in G:
        if g['c'] == c and i0 <= g['i'] <= i1:
            cls = 'cell' + (' unk' if g['p'] == '?' or g['i'] in mark else '') + (' hdl' if g['h'] else '')
            out.append('<span class="%s">%s<code>%s</code><b>%s</b></span>' % (cls, sp(g['k'], 32), esc(g['code']), esc(disp(g))))
    return '<span class="ilrow inl">%s</span>' % ''.join(out)

def lettersof(c, i0, i1):
    return ''.join(disp(g) for g in G if g['c'] == c and i0 <= g['i'] <= i1)

assert lettersof(3, 0, 5) == 'AME?ER' and lettersof(3, 31, 40) == 'A?SUCAOPEC' and lettersof(5, 22, 27) == 'S?COOL'
assert lettersof(2, 8, 13) == 'NORMAN' and lettersof(3, 14, 24) == 'ORGANISATION' and lettersof(4, 26, 35) == 'COMMONWELT'
assert lettersof(5, 44, 46) + lettersof(6, 0, 4) == 'INTRETED' and lettersof(4, 36, 46) == 'ASSOSIATIVE'
hseen = Counter(g['code'] for g in HG)
hopt_html, done = [], set()
for g, o in zip(HG, HOPTS):
    if g['code'] in done:
        continue
    done.add(g['code'])
    hopt_html.append('%s&thinsp;=&thinsp;<b>%s</b>%s' % (esc(NAMES[g['code']].split(' (')[0]), '/'.join(o),
                     ' (×%d)' % hseen[g['code']] if hseen[g['code']] > 1 else ''))
hopt_html = ' · '.join(hopt_html)
UNC = [
    ('The Discord handle (C6): settled by the poster', strip(6, 33, 42),
     'The last ten glyphs. Unlike the rest of the note, no context checks their letters. Glyph by glyph: ' + hopt_html + '. '
     'Taking each glyph’s most common letter gives <b>%s</b>, and the key allows %d strings in all (%s). '
     'The poster then commented that the correct handle is <b>Addmill444</b>, i.e. <b>%s</b>: one of those %d strings, '
     'with the bar read D and the three W glyphs read M, L, L. W reads all three letters elsewhere in the note too.'
     % (HTOP, HCOUNT, esc(HPATTERN), HANDLE, HCOUNT)),
    ('“A ME?ER” (C3)', strip(3, 0, 5),
     'Context wants <b>MEMBER</b>, but there are only five glyphs and the writer left a gap after “ME”. The fourth glyph is two widely spaced bars '
     '(<code>=</code>), which reads I five other times. Perhaps a slip for M+B, or “MEBER/MEMER”.'),
    ('“A?SUCAOPEC” (C3)', strip(3, 31, 40),
     'The club’s acronym. The first seven letters fit the full name the writer spells out right after it: '
     '<b>A</b>ll <b>B</b>ritish <b>S</b>tudents <b>U</b>nity [and] <b>C</b>ommonwealth <b>A</b>ssociative <b>O</b>rganisation = ABSUCAO. '
     'The second glyph is a plain upright bar, which reads Y in “YES”; B is drawn as ⊟ in “BRITISH”. What the trailing PEC stands for is not stated.'),
    ('“S?COOL” (C5)', strip(5, 22, 27),
     'SCHOOL is spelt <b>SCOOL</b> in C3, so this tiny tick is probably a stray mark. Small ticks read A or I elsewhere; '
     'it could also be a half-formed H.'),
    ('“NORMAN” (C2)', strip(2, 8, 13, mark=(12,)),
     'The Δ in this word is smudged (shaded in the photo). A is the only reading that makes the name match “NORMAN” in C1.'),
    ('“ORGANISATION” (C3)', strip(3, 14, 24, mark=(16,)),
     'Δ is written right against an H-like stroke and forms one slot, so the pair is read <b>GA</b>. Elsewhere G is <code>\\</code> or Δ itself.'),
    ('Spelling (glyphs secure)', strip(4, 26, 35),
     'The writer’s own spellings, not reading errors: <b>COMMONWELT</b> (no H), <b>ASSOSIATIVE</b>, <b>SCOOL</b>, '
     '<b>INTRETED</b> (INT|RETED across C5/C6), “U”/“UR” for you/you’re, and the British <b>ORGANISATION</b>.'),
    ('W, ⊔, Z, — (many columns)', '',
     'Some glyphs stand for several letters, and only context separates them: <code>W</code> = N/L/M, ⊔ = U/V/W, '
     'angular S = C/K, a bar = A/D/I, a small tick = A/I, ⅃ = E/C, Δ = A/G, ⊐ = E/F, ⊟ = B/D. '
     'Every word reads cleanly with one choice per glyph, so the reading is not in doubt, but a new message in this key would be ambiguous in places.'),
]
UNCROWS = '\n'.join('<tr><td><b>%s</b></td><td>%s<div class="small">%s</div></td></tr>' % (t, s, d) for t, s, d in UNC)

# solver table: one row per language, one column per input
LANGS = ['English', 'German', 'Dutch', 'French', 'Spanish', 'Italian', 'Portuguese', 'Swedish', 'Danish', 'Finnish']
INPUTS = ['transcription_v1', 'var_marks_deleted', 'var_reversed']
srows = []
for lang in LANGS:
    tds = []
    for name in INPUTS:
        r = solv.get(name, {}).get(lang)
        if not r:
            tds.append('<td class="n muted">—</td>')
            continue
        good = name == 'var_reversed' and lang == 'English'
        tip = 'best %.0f; nulls %s' % (r['best'], ', '.join('%.0f' % x for x in r['null']))
        tds.append('<td class="n%s" title="%s">%.0f <span class="muted">vs %.0f</span> · <b>%.3f</b>%s</td>'
                   % (' win' if good else '', tip, r['best'], max(r['null']), r['ratio'], '<br><b>readable English</b>' if good else ''))
    srows.append('<tr><td>%s</td>%s</tr>' % (lang, ''.join(tds)))
STABLE = '\n'.join(srows)

# stats
ncodes = len(set(g['code'] for g in G))
nwords = sum(len(column_text(c).split()) for c in range(1, 7))

# encoder crops: skip unclear, smudged and handle glyphs (the digit 4 only occurs in the handle, so it keeps those)
SMUDGED = {k for k, g in enumerate(G) if g['c'] == 2 and g['i'] == 12}
inst_clean = {}
for code, ks in inst.items():
    good = [k for k in ks if G[k]['p'] != '?' and not G[k]['h'] and k not in SMUDGED]
    inst_clean[code] = good or ks
# decoder word list: top 10k of Norvig's count_1w.txt + a few informal forms
WORDS = []
for w in [w.strip().upper() for w in open('work/words10k.txt')] + 'YOURE IVE WONT DIDNT DOESNT ISNT DISCORD U'.split():
    if w.isalpha() and w not in WORDS:
        WORDS.append(w)
WORDS = ' '.join(WORDS)

DATA = dict(W=W, H=H, glyphs=[{kk: g[kk] for kk in ('k', 'c', 'i', 'n', 'code', 'b', 'p', 'h', 'gap')} for g in G],
            names=NAMES, key={c: [[l, n] for l, n in v] for c, v in g2l.items()},
            l2g={l: [[c, n] for c, n in v] for l, v in l2g.items() if l != 'GA'} | {'4': [['4', 3]]},
            inst=inst_clean, amb=amb, note='\n'.join(src), words=WORDS)
DATAJSON = json.dumps(DATA, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

def answer_text(c):
    t = esc(COLTEXT[c])
    if c == 6:
        t = t.replace(HANDLE, '<span class="hdl" title="Discord handle, confirmed by the poster as Addmill444">%s</span><sup>*</sup>' % HANDLE)
    return t
ANSWER = '\n'.join('<div class="row"><div class="where">C%d · %s</div><div class="pt">%s</div></div>'
                   % (c, {1: 'right-most column', 6: 'left-most column'}.get(c, 'column %d' % c), answer_text(c)) for c in range(1, 7))

TRANS_POSTED = esc('\n'.join(src))
TRANS_READING = esc('\n'.join(s[::-1] for s in src))

page = open('work/report_template.html').read()
for k, v in dict(DATAJSON=DATAJSON, SVG=SVG, GTABLE=GTABLE, LTABLE=LTABLE, INTERLINEAR=INTERLINEAR, UNCROWS=UNCROWS,
                 STABLE=STABLE, ANSWER=ANSWER, NORMAL=esc(NORMAL), POST=POST, USER=USER, N=str(N), NCODES=str(ncodes),
                 NWORDS=str(nwords), TRANS_POSTED=TRANS_POSTED, TRANS_READING=TRANS_READING, HANDLE=HANDLE,
                 HCOUNT=str(HCOUNT), HPATTERN=esc(HPATTERN), HTOP=HTOP).items():
    page = page.replace('%%' + k + '%%', v)
assert '%%' not in page
open('index.html', 'w').write(page)
print('index.html written: %d glyphs, %d glyph types, %d words' % (N, ncodes, nwords))
