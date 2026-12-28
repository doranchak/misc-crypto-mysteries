"""Build index.html for r/codes 1g0c15g, round 3 (solved by u/codewarrior0; confirmed and refined here).
Usage: python3.11 -I work/build_report.py   (after work/solution.py and work/render_decoded.py)
Reads work/report_template.html, results/transcription_orig_v1.json, results/solution.json."""
import json, os, sys, html, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
R = lambda p: os.path.join(ROOT, p)
sys.path.insert(0, HERE)
import solution as so

H = lambda x: html.escape(str(x))
T = json.load(open(R('results/transcription_orig_v1.json')))
SOL = json.load(open(R('results/solution.json')))
S = T['S']
SLOTV = {'t': -0.07, 'm': 0.5, 'l': 0.84, 'b': 1.07}
SEG = {'T': ((0, 0), (1, 0)), 'B': ((0, 1), (1, 1)), 'L': ((0, 0), (0, 1)), 'R': ((1, 0), (1, 1)),
       'M': ((0, .5), (1, .5)), 'C': ((.5, 0), (.5, 1)), 'D': ((0, 0), (1, 1)), 'U': ((0, 1), (1, 0))}


def svg_glyph(name, dash=0, h=34):
    ln = ''.join('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke-width="6"/>' % (a * S, b * S, c * S, d * S)
                 for st in name for (a, b), (c, d) in [SEG[st]])
    cx = S / 2
    for dx in ([cx] if dash == 1 else [cx - 16, cx + 16] if dash == 2 else []):
        ln += '<rect x="%.1f" y="%.1f" width="22" height="6" fill="#222"/>' % (dx - 11, S * 1.27 - 3)
    return ('<svg class="mini" style="height:%dpx" viewBox="-8 -12 %.1f 120" xmlns="http://www.w3.org/2000/svg">%s</svg>'
            % (h, S + 16, ln))


def svg_col(tok, h=34):
    out = ''
    for i, s in enumerate('tmlb'):
        c = tok[i + 1]
        y = SLOTV[s] * S
        if c == 'o':
            out += '<circle class="r" cx="0" cy="%.1f" r="9" stroke-width="4.5"/>' % y
        elif c == '*':
            out += '<circle class="f" cx="0" cy="%.1f" r="11"/>' % y
        elif c == '|':
            out += '<line x1="0" y1="%.1f" x2="0" y2="%.1f" stroke-width="5"/>' % (y - 11, y + 11)
    return ('<svg class="mini" style="height:%dpx" viewBox="-16 -20 32 120" xmlns="http://www.w3.org/2000/svg">%s</svg>'
            % (h, out))


# ------------------------------------------------------------------ words and items
words = SOL['words']
items, gw = [], 0
lines_js = []
for li, seq in enumerate(T['lines'], 1):
    L, prev = [], None
    for it in seq:
        if prev is not None and it['word'] != prev:
            gw += 1
        prev = it['word']
        u = {'k': it['k'], 'x': it['x'], 'Y': round(it['Y'], 1), 't': it['tok'], 'gw': gw}
        if it['k'] == 'G':
            u['n'] = it['name']; u['d'] = it['dash']
        else:
            u['m'] = [[m[0], m[1][0], round(m[2], 1)] for m in it['marks']]
        L.append(u)
        items.append((it, gw))
    lines_js.append(L)
    gw += 1
# global word ids above restart per line incorrectly if a line's first word continues; normalise:
flat_words = []
for li, L in enumerate(lines_js):
    for u in L:
        if not flat_words or flat_words[-1] != (li, u['gw']):
            flat_words.append((li, u['gw']))
remap = {k: i for i, k in enumerate(flat_words)}
for li, L in enumerate(lines_js):
    for u in L:
        u['gw'] = remap[(li, u['gw'])]
assert len(flat_words) == len(words), (len(flat_words), len(words))

# occurrences per token and per decoded sound
tok_words = collections.defaultdict(list)
tok_count = collections.Counter()
for li, L in enumerate(lines_js):
    for u in L:
        tok_count[u['t']] += 1
        g = words[u['gw']]['gloss']
        if g not in tok_words[u['t']]:
            tok_words[u['t']].append(g)

# ------------------------------------------------------------------ tables
WORDROWS = []
for w in words:
    WORDROWS.append('<tr><td class="small muted">L%d</td><td class="mono small">%s</td><td class="mono">%s</td><td>%s</td></tr>'
                    % (w['line'], H(' '.join(w['tokens'])), H(w['ipa']), H(w['gloss'])))

CONSROWS = []
for name, (ipa, resp, arpa) in so.CONS.items():
    n = tok_count[name]
    CONSROWS.append('<tr><td>%s</td><td class="mono">%s</td><td class="snd c">%s</td><td class="mono">%s</td><td class="n">%d</td><td class="small">%s</td></tr>'
                    % (svg_glyph(name), name, H(ipa), H(resp), n, H(', '.join(tok_words[name]))))

VOWROWS = []
for (t, b), (ipa, resp, arpa) in so.VOW.items():
    plain, dotted = '[%s..%s]' % (t, b), '[%s*.%s]' % (t, b)
    n = tok_count[plain] + tok_count[dotted]
    ws = tok_words[plain] + [x for x in tok_words[dotted] if x not in tok_words[plain]]
    extra = (' <span class="small muted">(%d with syllable dot <code>%s</code>)</span>' % (tok_count[dotted], dotted)) if tok_count[dotted] else ''
    VOWROWS.append('<tr><td>%s</td><td class="mono">%s%s</td><td class="snd v">%s</td><td class="mono">%s</td><td class="n">%d</td><td class="small">%s</td></tr>'
                   % (svg_col(plain, 56), plain, extra, H(ipa), H(resp), n, H(', '.join(ws))))

mdots = sum(c for t, c in tok_count.items() if t[0] == '[' and t[2] == '*')
mdot_alone = tok_count['[.*..]']
MARKROWS = [
    '<tr><td>%s</td><td>middle, dot</td><td class="snd p">·</td><td class="n">%d</td><td class="small">syllable break: %d with a vowel in the same column, %d alone (%s)</td></tr>'
    % (svg_col('[.*..]', 56), mdots, mdots - mdot_alone, mdot_alone, H(', '.join(tok_words['[.*..]']))),
    '<tr><td>%s</td><td>middle, ring</td><td class="snd p">—</td><td class="n">%d</td><td class="small">dash: descended—or so legend has it—from</td></tr>'
    % (svg_col('[.o..]', 56), tok_count['[.o..]']),
    '<tr><td>%s</td><td>low, dot</td><td class="snd p">.</td><td class="n">%d</td><td class="small">full stop: B.C.E. (×3), after 347/8 and after Athens</td></tr>'
    % (svg_col('[..*.]', 56), tok_count['[..*.]']),
    '<tr><td>%s</td><td>low, ring</td><td class="snd p">,</td><td class="n">%d</td><td class="small">comma: after father, Ariston and Codrus</td></tr>'
    % (svg_col('[..o.]', 56), tok_count['[..o.]']),
]

ROMROWS = []
rom_ex = collections.defaultdict(list)
for li, L in enumerate(lines_js):
    for u in L:
        if u['k'] == 'G' and (u['n'] in so.ROMAN or u['n'] in so.NUMSEP):
            tok = u['t']
            if tok not in rom_ex[u['n']]:
                rom_ex[u['n']].append(tok)
for name, letter in list(so.ROMAN.items()) + list(so.NUMSEP.items()):
    val = so.RVAL.get(letter, '')
    ex = ', '.join('<code>%s</code> = %s' % (H(t), H(letter * (int(t.split('_')[1]) + 1) if '_' in t else letter))
                   for t in rom_ex[name])
    ROMROWS.append('<tr><td>%s</td><td class="mono">%s</td><td class="snd r">%s</td><td class="n">%s</td><td class="small">%s</td></tr>'
                   % (svg_glyph(name), name, H(letter), val, ex))

MK = {'.': 'none', 'o': 'ring o', '*': 'dot *', '|': 'tick |'}
grid = ['<tr><th>top ↓ / bottom →</th>' + ''.join('<th>%s</th>' % MK[b] for b in '.o*|') + '</tr>']
for t in '.o*|':
    row = '<tr><th>%s</th>' % MK[t]
    for b in '.o*|':
        if (t, b) == ('.', '.'):
            row += '<td class="small muted">(no vowel)</td>'
        elif (t, b) in so.VOW:
            ipa, resp, _ = so.VOW[(t, b)]
            row += '<td><span class="snd v" style="font:700 22px var(--mono);color:var(--vow)">%s</span><br>%s</td>' % (H(ipa), svg_col('[%s..%s]' % (t, b), 30))
        else:
            row += '<td style="background:#f4f2ec;color:#bbb">–</td>'
    grid.append(row + '</tr>')

KEYTEXT = []
KEYTEXT.append('# consonant glyphs')
KEYTEXT += ['%-6s = %-3s (%s)' % (n, v[0], v[1]) for n, v in so.CONS.items()]
KEYTEXT.append('# vowel columns [t m l b]; a dot in the middle slot (m) = syllable break')
KEYTEXT += ['[%s..%s] = %-3s (%s)' % (t, b, v[0], v[1]) for (t, b), v in so.VOW.items()]
KEYTEXT.append('# other marks')
KEYTEXT += ['[.*..] = syllable break', '[.o..] = dash', '[..*.] = full stop', '[..o.] = comma']
KEYTEXT.append('# Roman numerals; _n = n underline dashes = n extra copies')
KEYTEXT += ['%-6s = %s' % (n, l) for n, l in so.ROMAN.items()] + ['C      = / (alternative reading)']

REF = [
    ('Method', 'phonetic substitution; passage identified as the introduction to Grube\'s <i>Republic</i>',
     '<b>confirmed.</b> One key decodes all 145 symbols, and the text is the source passage word for word.'),
    ('Letter labels', 'p l d o · z · (traditionally: r d l n) · th o t · t · h a v · b e n · b o r n · n · b … s · a n d · t · h a v · d d · n · h z · f th r · a r s t o n · w z · d s e n d d · o r · s o · l g n d · h a z · t · f r m · k r e s · th · l a s t · k ng · v · a th n z',
     '<b>all confirmed.</b> The worksheet\'s "g" in <i>legend</i> is dʒ (<code>TBD</code>). The same glyph is the unlabelled d before r in <i>Codrus</i>.'),
    ('Unlabelled glyphs', '<code>TLBU</code> (first glyph of <i>traditionally</i>) and <code>TBD</code> in <i>Codrus</i>',
     '<code>TLBU</code> = tʃ and <code>TBD</code> = dʒ, written for the affricated clusters tr and dr. dʒ is confirmed by <i>legend</i>.'),
    ('Vowels', 'a, e and o on some of the vowel columns', 'the full table of 11 vowels, with the slot logic (<a href="#key">key</a>)'),
    ('Middle-slot dots', 'not labelled; drawn as • in "Ariston"', '<b>syllable breaks</b>, %d of them: %d share a column with a vowel and %d stand alone' % (mdots, mdots - mdot_alone, mdot_alone)),
    ('Middle-slot rings', 'read as parentheses "( or so legend has it )"', '<b>dashes</b>, as in the source: "descended—or so legend has it—from"'),
    ('Low marks', 'not labelled', 'low dot = full stop (5, three of them in B.C.E.), low ring = comma (3)'),
    ('Underlined words', 'purple boxes, not decoded; the plaintext as relayed says "429 BC"',
     '<b>Roman numerals</b> <code>CDXXVIII</code> = <b>428</b> and <code>CCCXLVII/III</code> = 347/8, with "BC" written <b>B.C.E.</b> All three Hackett editions have 428.'),
    ('"traditionally"', 'written in brackets; l and n labelled in that order', 'an encoder slip: l and n swapped (<code>…ʃɪ·lə·niː</code> for <code>…ʃə·nə·liː</code>)'),
    ('"Plato"', 'p l d o', '<b>confirmed</b>: <code>pleɪ·doʊ</code>, with the American flapped t written as d'),
    ('Edition', 'Grube\'s translation of the <i>Republic</i>', 'the wording, "428 BCE" and "347/8", is from <i>Readings in Ancient Greek Philosophy</i>, 5th ed. (2016). The 1992 <i>Republic</i> has "428 B.C." and "348" (<a href="#source">editions</a>).'),
]
REFROWS = ['<tr><td><b>%s</b></td><td class="small">%s</td><td class="small">%s</td></tr>' % r for r in REF]

REASON = {
    'Plato': 'American flapping: the t between vowels is a quick [ɾ], written d',
    'traditionally': 'affricated tr [tʃɹ]; "-tion" with ɪ; and an encoder slip: the l and n glyphs changed places',
    'been': 'written bɛn ("ben")',
    'Ariston': 'not in CMUdict (reference æ r ɪ s t ɑ n). The OP has the ɔ of <i>thought</i> in "-ston"',
    'descended': 'first syllable reduced to ə',
    'from': 'CMUdict has ʌ. The OP uses the ɑ of <i>father</i> and <i>was</i>, and the text has no separate ʌ',
    'Codrus': 'not in CMUdict (reference k oʊ d r ə s). Affricated dr [dʒɹ], written with the dʒ of <i>legend</i>',
}
DICTROWS = []
for w in words:
    if 'dict' in w:
        ok = w['dist'] == 0
        DICTROWS.append('<tr><td>%s</td><td class="mono small">%s</td><td class="mono small">%s</td><td class="n">%d</td><td class="%s small">%s</td></tr>'
                        % (H(w['gloss']), H(' '.join(w['arpa'])), H(w['dict']), w['dist'], 'ok' if ok else 'diff',
                           'identical' if ok else '<code>%s</code>: %s' % (H(' '.join(w['diffs'])), REASON.get(w['gloss'], ''))))
    elif 'roman' in w:
        DICTROWS.append('<tr><td>%s</td><td class="mono small" colspan="2">Roman %s</td><td class="n">–</td><td class="ok small">= %s</td></tr>'
                        % (H(w['gloss']), H(w['roman']['letters']), H(' or '.join(map(str, w['roman']['values'])))))

TRANS = ''.join(l for l in open(R('results/transcription_orig_v1.txt')) if l.startswith('L'))

DATA = {'S': S, 'lines': lines_js,
        'words': [{'line': w['line'], 'gloss': w['gloss'], 'ipa': w['ipa'], 'tokens': w['tokens']} for w in words],
        'key': {'cons': {k: [v[0], v[1]] for k, v in so.CONS.items()},
                'vow': {t + b: [v[0], v[1]] for (t, b), v in so.VOW.items()},
                'roman': so.ROMAN, 'numsep': so.NUMSEP}}

page = open(os.path.join(HERE, 'report_template.html')).read()
rep = {
    '{{PLAIN}}': H(SOL['plaintext_from_cipher']),
    '{{SOURCE}}': H(so.SOURCE),
    '{{WORDROWS}}': '\n'.join(WORDROWS),
    '{{CONSROWS}}': '\n'.join(CONSROWS),
    '{{VOWROWS}}': '\n'.join(VOWROWS),
    '{{MARKROWS}}': '\n'.join(MARKROWS),
    '{{ROMROWS}}': '\n'.join(ROMROWS),
    '{{VOWGRID}}': '\n'.join(grid),
    '{{KEYTEXT}}': H('\n'.join(KEYTEXT)),
    '{{REFROWS}}': '\n'.join(REFROWS),
    '{{DICTROWS}}': '\n'.join(DICTROWS),
    '{{TRANS}}': H(TRANS),
    '{{DATA}}': json.dumps(DATA, ensure_ascii=False, separators=(',', ':')),
}
for k, v in rep.items():
    assert k in page, k
    page = page.replace(k, v)
import re
assert not re.search(r'\{\{[A-Z]+\}\}', page)
open(R('index.html'), 'w').write(page)
print('wrote index.html', len(page))
