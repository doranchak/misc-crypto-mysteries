"""Build index.html for the DC bridge Paleo-Hebrew sign.
Reads results/transcription.json, results/comparison.json,
results/glyph_sheet.json and the macOS copy of Noto Sans Phoenician
(SIL OFL 1.1), which is embedded in the page as base64."""
import json, sys, base64, html, difflib

ROOT = sys.argv[1]
T = json.load(open(f'{ROOT}/results/transcription.json'))
C = json.load(open(f'{ROOT}/results/comparison.json'))
SH = json.load(open(f'{ROOT}/results/glyph_sheet.json'))
FONT = base64.b64encode(open('/System/Library/Fonts/Supplemental/NotoSansPhoenician-Regular.ttf', 'rb').read()).decode()
CELL = SH['cell']
SHEET_W, SHEET_H = 1152, 1440
FINAL = {'כ': 'ך', 'מ': 'ם', 'נ': 'ן', 'פ': 'ף', 'צ': 'ץ'}
UNF = str.maketrans('ךםןףץ', 'כמנפצ')
fin = lambda w: w[:-1] + FINAL.get(w[-1], w[-1])
esc = html.escape

LET = [  # letter, name, translit, Phoenician, description of the sign as drawn
 ('א', 'alef', 'ʾ', '𐤀', 'an open angle like ≮ or a sideways 4, crossed by a stroke'),
 ('ב', 'bet', 'b', '𐤁', 'a 9 with a foot (a flat stroke along the bottom)'),
 ('ג', 'gimel', 'g', '𐤂', '(not on the sign)'),
 ('ד', 'dalet', 'd', '𐤃', 'a plain triangle Δ'),
 ('ה', 'he', 'h', '𐤄', 'a backwards E on a long stem: a top bar and two short bars, like ㅋ'),
 ('ו', 'waw', 'w', '𐤅', 'a fork, like Y'),
 ('ז', 'zayin', 'z', '𐤆', '(not on the sign)'),
 ('ח', 'het', 'ḥ', '𐤇', 'a square with one diagonal (a simplified form of the ladder-shaped 𐤇)'),
 ('ט', 'tet', 'ṭ', '𐤈', '(not on the sign)'),
 ('י', 'yod', 'y', '𐤉', 'a Z with a short bar across the middle'),
 ('כ', 'kaf', 'k', '𐤊', 'a stem with two short strokes at the top left'),
 ('ל', 'lamed', 'l', '𐤋', 'an L'),
 ('מ', 'mem', 'm', '𐤌', 'a fork with a bent, zigzag left arm (5×); once (R1) a W on a stilt'),
 ('נ', 'nun', 'n', '𐤍', 'a zigzag hook (u/i-t-i-o-d: “a right angle with a swish”)'),
 ('ס', 'samekh', 's', '𐤎', 'a stem crossed by three short bars'),
 ('ע', 'ayin', 'ʿ', '𐤏', 'an O'),
 ('פ', 'pe', 'p', '𐤐', 'a loop on a stem, like 9 or P; drawn the same as resh'),
 ('צ', 'tsade', 'ṣ', '𐤑', 'a stem with one short side stroke (u/i-t-i-o-d: “the PR-24 character”)'),
 ('ק', 'qof', 'q', '𐤒', 'a circle on a stem, with the stem running through it'),
 ('ר', 'resh', 'r', '𐤓', 'a 9 without a foot'),
 ('ש', 'shin', 'š', '𐤔', 'a W'),
 ('ת', 'taw', 't', '𐤕', 'a +'),
]
LETD = {l[0]: l for l in LET}

# ---- words in each panel (right panel first = Hebrew reading order) -------
WORDINFO = {
 'R': [('קומה', 'קומה', 'kumah', 'Arise / rise up'),
       ('יהוה', 'יהוה', 'YHWH', 'O LORD'),
       ('ויפוצו', 'ויפצו', 'veyafutzu', 'and let … be scattered'),
       ('עיבכה', 'איביך', 'oyvekha', 'your enemies'),
       ('וינוסו', 'וינסו', 'veyanusu', 'and let … flee'),
       ('משנכה', 'משנאיך', "mesan'ekha", 'those who hate you'),
       ('מיפנכה', 'מפניך', 'mipanekha', 'before you')],
 'L': [('ברוך', 'ברוך', 'barukh', 'Blessed'),
       ('אתה', 'אתה', 'atah', 'are you'),
       ('יהוה', 'יהוה', 'YHWH', 'LORD'),
       ('אלהנו', 'אלהינו', 'eloheinu', 'our God'),
       ('מלך', 'מלך', 'melekh', 'King of'),
       ('העלם', 'העולם', "ha'olam", 'the universe.'),
       ('שמע', 'שמע', 'shema', 'Hear,'),
       ('ישראל', 'ישראל', "yisra'el", 'O Israel:'),
       ('יהוה', 'יהוה', 'YHWH', 'the LORD'),
       ('אלהנו', 'אלהינו', 'eloheinu', 'our God,'),
       ('יהוה', 'יהוה', 'YHWH', 'the LORD'),
       ('אחד', 'אחד', 'echad', 'is one.')],
}
words = []        # global list, right panel then left panel
gword = {}        # glyph id -> global word index
letter_of = {g['id']: g['letter'] for L in T['lines'] for g in L['glyphs']}
for panel in 'RL':
    carry = None
    for L in [x for x in T['lines'] if x['line'][0] == panel]:
        ids = L['glyph_ids_reading_order']
        for j, wid in enumerate(ids):
            if carry is not None and j == 0:   # lone ו at the end of the previous line
                words[carry]['ids'] += wid; words[carry]['lines'].append(L['line'])
                for i in wid: gword[i] = carry
                carry = None; continue
            words.append({'panel': panel, 'ids': list(wid), 'lines': [L['line']]})
            for i in wid: gword[i] = len(words) - 1
            if panel == 'R' and ''.join(letter_of[i] for i in wid) == 'ו' and j == len(ids) - 1:
                carry = len(words) - 1
    pw = [w for w in words if w['panel'] == panel]
    assert len(pw) == len(WORDINFO[panel])
    for w, (he, std, tr, gl) in zip(pw, WORDINFO[panel]):
        he, std = he.translate(UNF), std.translate(UNF)
        assert ''.join(letter_of[i] for i in w['ids']) == he, (he, w)
        w.update(he=he, std=std, tr=tr, gl=gl)
assert [w['he'] for w in words] == T['right_words'] + T['left_words']

# ---- glyph records for JS ------------------------------------------------
BX0, BY0, BX1, BY1 = T['board_crop']
BW, BH = BX1 - BX0, BY1 - BY0
spritepos = {}
for let, lst in SH['sprite'].items():
    for x, y, gid in lst: spritepos[gid] = (x, y)
G = []
for L in T['lines']:
    for g in L['glyphs']:
        x0, y0, x1, y1 = g['box']; p = 6
        G.append({'id': g['id'], 'ln': L['line'], 'l': g['letter'],
                  'b': [round((x0 - p - BX0) / BW * 100, 2), round((y0 - p - BY0) / BH * 100, 2),
                        round((x1 - x0 + 2 * p) / BW * 100, 2), round((y1 - y0 + 2 * p) / BH * 100, 2)],
                  'w': gword.get(g['id'], -1), 's': spritepos[g['id']]})
counts = {}
for g in G:
    if g['l'] != '·': counts[g['l']] = counts.get(g['l'], 0) + 1

def spr(gid, size=40):
    x, y = spritepos[gid]; f = size / CELL
    return (f'<span class="spr" style="width:{size}px;height:{size}px;background-size:{SHEET_W*f:.0f}px {SHEET_H*f:.0f}px;'
            f'background-position:-{x*f:.0f}px -{y*f:.0f}px"></span>')

# ---- static HTML pieces --------------------------------------------------
def line_rows():
    out = []
    for L in [x for x in T['lines'] if x['line'][0] == 'R'] + [x for x in T['lines'] if x['line'][0] == 'L']:
        signs = '<span class="wgap"></span>'.join(''.join(spr(i, 34) for i in w) for w in L['glyph_ids_reading_order'])
        heb = ' '.join(fin(w) if not (L['line'][0] == 'R' and w == 'ו' and k == len(L['words']) - 1) else w
                       for k, w in enumerate(L['words']))
        pal = ' '.join(''.join(LETD[c][3] for c in w) for w in L['words'])
        lat = ' '.join(''.join(LETD[c][2] for c in w) for w in L['words'])
        n = sum(len(w) for w in L['words'])
        out.append(f'<tr><td class="mono">{L["line"]}</td><td><span class="signs">{signs}</span></td>'
                   f'<td class="heb">{esc(heb)}</td><td class="phn">{pal}</td><td class="mono">{esc(lat)}</td><td class="num">{n}</td></tr>')
    return '\n'.join(out)

def key_rows():
    out = []
    for let, name, tr, ph, desc in LET:
        ex = SH['sprite'].get(let, [])
        cells = ''.join(spr(gid, 38) for _, _, gid in ex) if ex else '<span class="small">—</span>'
        cls = '' if ex else ' class="na"'
        out.append(f'<tr{cls}><td class="heb">{let}</td><td>{name}</td><td class="mono">{tr}</td><td class="phn">{ph}</td>'
                   f'<td class="num">{counts.get(let, 0)}</td><td>{cells}</td><td class="small">{esc(desc)}</td></tr>')
    ex = SH['sprite']['·'][0][2]
    out.append(f'<tr><td class="heb">·</td><td>word divider</td><td class="mono">·</td><td class="phn">·</td><td class="num">1</td><td>{spr(ex, 38)}</td>'
               f'<td class="small">a dot between אלהנו and מלך in L3 (a dot below the mem in L4 may be another, or a speck)</td></tr>')
    return '\n'.join(out)

def sign_rows():
    """sign -> letter: one row per distinct drawn form"""
    forms = [
     ('≮ / sideways 4', 'א'), ('9 with a foot', 'ב'), ('Δ triangle', 'ד'), ('ㅋ (bars on a stem)', 'ה'),
     ('Y fork', 'ו'), ('square with a diagonal', 'ח'), ('Z with a middle bar', 'י'), ('stem with two strokes top left', 'כ'),
     ('L', 'ל'), ('fork with a bent left arm', 'מ'), ('W on a stilt (R1 only)', 'מ'), ('zigzag hook', 'נ'),
     ('stem with three bars', 'ס'), ('O', 'ע'), ('9 / P loop on a stem', 'פ or ר'), ('stem with a side stroke', 'צ'),
     ('circle on a stem', 'ק'), ('W', 'ש'), ('+', 'ת'), ('dot', 'word divider')]
    pick = {'W on a stilt (R1 only)': [g['id'] for g in G if g['ln'] == 'R1' and g['l'] == 'מ'],
            'fork with a bent left arm': [g['id'] for g in G if g['l'] == 'מ' and g['ln'] != 'R1'],
            '9 / P loop on a stem': [g['id'] for g in G if g['l'] in 'פר'],
            'dot': [g['id'] for g in G if g['l'] == '·']}
    out = []
    for desc, let in forms:
        ids = pick.get(desc) or [g['id'] for g in G if g['l'] == let]
        names = (' or '.join(f'<span class="heb">{LETD[x][0]}</span> {LETD[x][1]}' for x in let.split(' or '))
                 if let in LETD or ' or ' in let else esc(let))
        out.append(f'<tr><td>{"".join(spr(i, 34) for i in ids[:8])}</td><td>{esc(desc)}</td><td>{names}</td><td class="num">{len(ids)}</td></tr>')
    return '\n'.join(out)

def diff_html(ref, wr):
    a, b = [], []
    for tag, a0, a1, b0, b1 in difflib.SequenceMatcher(None, ref, wr).get_opcodes():
        if tag == 'equal':
            a.append(esc(ref[a0:a1])); b.append(esc(wr[b0:b1]))
        else:
            if a1 > a0: a.append(f'<span class="del">{esc(ref[a0:a1])}</span>')
            if b1 > b0: b.append(f'<span class="ins">{esc(wr[b0:b1])}</span>')
    return ''.join(a), ''.join(b)

NOTES = {
 'ויפוצו': 'plene: vowel letter ו for the u (Psalm 68:2 spells it this way too)',
 'עיבכה': 'ע written for silent א; the second י left out; ending ‑כה for ‑ך',
 'וינוסו': 'plene: vowel letter ו for the u (as in Psalm 68:2)',
 'משנכה': 'silent א and the י left out; ending ‑כה for ‑ך',
 'מיפנכה': 'vowel letter י after מ for the i; the י before the ending left out; ‑כה for ‑ך',
 'אלהנו': 'the י of ‑ינו left out',
 'העלם': 'without the vowel letter ו (a spelling also found in the Bible)',
}
NOTES_PS = {
 'קומה': 'psalm: “let (God) arise”, third person',
 'יהוה': 'psalm: אלהים “God”',
 'ויפוצו': 'sign adds ו “and”, as Num 10:35 does; same full spelling',
 'עיבכה': 'psalm: “his enemies”; sign: “your enemies”',
 'משנכה': 'psalm: “those who hate him”; sign: “… you”',
 'מיפנכה': 'psalm: “before him”; sign: “before you”',
}
def comp_tables():
    out = []
    for seg in C['segments']:
        rows = []
        for r in seg['rows']:
            a, b = diff_html(fin(r['reference']), fin(r['written']))
            notes = NOTES_PS if seg['key'] == 'Ps 68:2' else NOTES
            note = '' if r['same'] else esc(notes.get(r['written'], ''))
            rows.append(f'<tr><td class="heb">{a}</td><td class="heb">{b}</td><td>{"✓" if r["same"] else ""}</td><td class="small">{note}</td></tr>')
        out.append(f'<h3>{esc(seg["title"])}</h3><table class="cmp"><tr><th>reference</th><th>on the sign</th><th>same</th><th>note</th></tr>{"".join(rows)}</table>')
    return '\n'.join(out)

DATA = {'G': G, 'W': [{k: w[k] for k in ('panel', 'he', 'std', 'tr', 'gl', 'ids', 'lines')} for w in words],
        'LET': [{'l': l[0], 'n': l[1], 't': l[2], 'p': l[3]} for l in LET],
        'sprite': {k: [v[2] for v in vs] for k, vs in SH['sprite'].items()},
        'cell': CELL, 'sheet': [SHEET_W, SHEET_H]}

right_txt = ' '.join(fin(w) for w in T['right_words'])
left_txt = ' '.join(fin(w) for w in T['left_words'])
right_ph = ' '.join(''.join(LETD[c][3] for c in w) for w in T['right_words'])
left_ph = ' '.join(''.join(LETD[c][3] for c in w) for w in T['left_words'])

TEMPLATE = open(f'{ROOT}/work/template.html', encoding='utf-8').read()
page = (TEMPLATE.replace('%%FONT%%', FONT)
        .replace('%%DATA%%', json.dumps(DATA, ensure_ascii=False, separators=(',', ':')))
        .replace('%%RIGHT_TXT%%', right_txt).replace('%%LEFT_TXT%%', left_txt)
        .replace('%%RIGHT_PH%%', right_ph).replace('%%LEFT_PH%%', left_ph)
        .replace('%%LINE_ROWS%%', line_rows()).replace('%%KEY_ROWS%%', key_rows())
        .replace('%%SIGN_ROWS%%', sign_rows()).replace('%%COMP%%', comp_tables())
        .replace('%%NLET%%', str(T['letter_count'])))
assert '%%' not in page, page[page.index('%%') - 50: page.index('%%') + 50]
open(f'{ROOT}/index.html', 'w', encoding='utf-8').write(page)
print('wrote index.html', len(page))
