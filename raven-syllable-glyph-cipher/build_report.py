#!/usr/bin/env python3
"""Build index.html for r/Decoders 1v7ku9k (u/Aleeeeeeeeeeeeeeeee2, 27 Jul 2026):
"Wanted to give a challenge to yall" (also r/Cipher 1v7ks70, same photo).

Solution: a home-made syllable-block script.  Each glyph is one block read
first consonant + second consonant + vowel; the vowel is shown by the two big
marks in the left column, the consonants by small mark clusters on the right.
The text is the first four lines of Edgar Allan Poe's "The Raven" (1845),
respelled by ear (onse, drearee, kwaint, kurious, mai, shamber ...).

Inputs: transcription.json (from work/make_transcription.py), work/key.py.
    python3 build_report.py      # -> index.html, decrypt.txt, key.json
"""
import html, json, os, sys
from collections import Counter, defaultdict
from itertools import groupby

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'work'))
from key import VOWEL, TR, BR  # noqa: E402

E = html.escape
T = json.load(open(os.path.join(HERE, 'transcription.json'), encoding='utf-8'))
IMG = 'source/gbs9f7cc1ofh1.jpg'
IW, IH = 3479, 1960

# ------------------------------------------------------------------ shapes
# Drawn on a 100x100 cell.  Big marks sit in the left column (x~24), top
# half centred y=27, bottom half y=73.  Consonant forms are given in
# "half" coordinates (first row y=16, second row y=37, tall strokes 6..46)
# and shifted down 46 for the lower-right quarter.
def o(x, y, rx=5, ry=7.5): return ['o', x, y, rx, ry]
def ln(x1, y1, x2, y2): return ['l', x1, y1, x2, y2]
def dash(x, y, w=7): return ln(x - w, y, x + w, y)
def one(x, y, h=7): return ln(x, y - h, x, y + h)
def cross(x, y, s=6): return ['x', x, y, s]

BIG = {
    '0': lambda cy: [o(24, cy, 9, 15)],
    '1': lambda cy: [ln(24, cy - 16, 24, cy + 16)],
    '-': lambda cy: [ln(12, cy, 36, cy)],
    'x': lambda cy: [ln(14, cy - 14, 34, cy + 14), ln(34, cy - 14, 14, cy + 14)],
}
TALL = lambda x: ln(x, 6, x, 46)
SLASH = ln(80, 7, 66, 45)      # "/"
BSLASH = ln(64, 7, 78, 45)     # "\"
FORMS = {   # form id -> primitives (half coordinates)
    'none_T': [cross(60, 16), dash(60, 37)],
    'none_B': [cross(60, 16), o(60, 37)],
    'k': [o(60, 16), dash(60, 37)],
    'v': [o(60, 13), dash(60, 29), dash(60, 41)],
    'n': [o(60, 16), dash(84, 16), o(60, 37), o(84, 37)],
    'r': [dash(60, 16), o(84, 16), o(60, 37), dash(84, 37)],
    'p': [o(60, 16), o(84, 16), dash(60, 37), o(84, 37)],
    's': [o(58, 16), dash(58, 37), TALL(71), o(84, 16), one(84, 37)],
    'm': [o(57, 37), BSLASH, o(86, 15)],
    't': [o(57, 37), BSLASH, dash(86, 14)],
    'l': [o(57, 37), BSLASH],
    'g': [o(58, 16), SLASH],
    'f': [ln(74, 7, 60, 45), o(85, 37)],
    'w': [one(57, 16), ln(78, 7, 64, 45), o(86, 37)],
    'd': [TALL(61), o(82, 26, 8, 15)],
    # lower-right (second consonant) forms
    'B_h': [o(58, 16), SLASH, one(86, 37)],
    'B_q': [dash(58, 16), SLASH, one(86, 37)],         # seen once (1.11), letter unknown
    'B_g': [TALL(58), ln(63, 8, 76, 45), o(86, 15)],
    'B_d': [TALL(60), one(82, 16), o(82, 37)],
    'B_p': [dash(58, 31), ln(76, 7, 64, 45), o(86, 37)],
    'B_l': [o(56, 15), one(56, 37), ln(77, 7, 66, 45), one(86, 15), o(86, 37)],
    'B_s': [o(58, 16), dash(58, 37), TALL(71), o(84, 16), one(84, 37)],
    'B_r': [dash(58, 16), o(58, 37), TALL(71), one(84, 16), dash(84, 37)],
    'B_t': [dash(55, 41), ln(61, 8, 71, 45), one(84, 15), o(84, 37)],
    'B_w': [one(57, 16), ln(78, 7, 64, 45), o(86, 37)],
    'B_b': [ln(54, 6, 92, 46), ln(92, 6, 54, 46)],
    'blot': [['b', 70, 20, 14, 12]],
}
TR_FORM = {'A': 'none_T', 'B': 'k', 'C': 'n', 'D': 'r', 'E': 'p', 'F': 'm', 'G': 't', 'H': 'l', 'I': 'g',
           'J': 'w', 'K': 'f', 'L': 'd', 'M': 's', 'N': 'v', '?': 'blot'}
BR_FORM = {'a': 'none_B', 'b': 'B_h', 'c': 'B_q', 'd': 'B_g', 'e': 'B_d', 'f': 'B_p', 'g': 'B_l', 'h': 'B_s',
           'i': 'B_r', 'j': 'B_t', 'k': 'B_w', 'X': 'B_b'}
VCODE = {v: k for k, v in VOWEL.items()}

def prim_svg(p, dy=0):
    t = p[0]
    if t == 'o': return f'<ellipse cx="{p[1]}" cy="{p[2]+dy}" rx="{p[3]}" ry="{p[4]}"/>'
    if t == 'l': return f'<line x1="{p[1]}" y1="{p[2]+dy}" x2="{p[3]}" y2="{p[4]+dy}"/>'
    if t == 'x':
        x, y, s = p[1], p[2] + dy, p[3]
        return f'<line x1="{x-s}" y1="{y-s}" x2="{x+s}" y2="{y+s}"/><line x1="{x+s}" y1="{y-s}" x2="{x-s}" y2="{y+s}"/>'
    if t == 'b': return f'<ellipse class="fill" cx="{p[1]}" cy="{p[2]+dy}" rx="{p[3]}" ry="{p[4]}"/>'
    return ''

def glyph_svg(TL, TRc, BL, BRc, size=46, cls='gl'):
    ps = [prim_svg(p) for p in BIG[TL](27)] + [prim_svg(p) for p in BIG[BL](73)]
    ps += [prim_svg(p) for p in FORMS[TR_FORM[TRc]]] + [prim_svg(p, 46) for p in FORMS[BR_FORM[BRc]]]
    return f'<svg class="{cls}" viewBox="0 0 100 100" width="{size}" height="{size}">{"".join(ps)}</svg>'

def part_svg(kind, val, size=40):
    """kind: 'V' (vowel pair), 'T' (upper-right form id), 'B' (lower-right form id)."""
    if kind == 'V':
        TL, BL = val
        ps = [prim_svg(p) for p in BIG[TL](27)] + [prim_svg(p) for p in BIG[BL](73)]
        ps.append('<rect class="ghost" x="46" y="4" width="50" height="92"/>')
    elif kind == 'T':
        ps = [prim_svg(p) for p in FORMS[val]] + ['<rect class="ghost" x="4" y="4" width="38" height="92"/>',
                                                  '<rect class="ghost" x="46" y="52" width="50" height="44"/>']
    else:
        ps = [prim_svg(p, 46) for p in FORMS[val]] + ['<rect class="ghost" x="4" y="4" width="38" height="92"/>',
                                                      '<rect class="ghost" x="46" y="4" width="50" height="44"/>']
    return f'<svg class="gl" viewBox="0 0 100 100" width="{size}" height="{size}">{"".join(ps)}</svg>'

def crop(cell, w=58, extra=''):
    x0, y0, x1, y1 = cell['box']
    pad = 10
    x0 -= pad; x1 += pad; y0 -= 4; y1 += 4
    s = w / (x1 - x0)
    h = round((y1 - y0) * s)
    title = f"{cell['id']}" + (f" · {cell['code']} = {cell['read'] or '∅'}" if cell.get('code') else ' · crossed out')
    return (f'<span class="crop{extra}" title="{E(title)}" data-cell="{cell["id"]}" style="width:{w}px;height:{h}px;'
            f'background-size:{IW*s:.1f}px {IH*s:.1f}px;background-position:{-x0*s:.1f}px {-y0*s:.1f}px"></span>')

# ------------------------------------------------------------------ reading
WORDS = []
for w, g in groupby(T, key=lambda d: d['word']):
    g = list(g)
    WORDS.append(g)

# writer's word -> Poe's word, note, kind (ok / spell / slip)
POE = [
    ('Once', 'spell', '“once” respelled by sound: o + nse'),
    ('upon', 'ok', ''), ('a', 'ok', ''),
    ('midnight', 'slip', 'glyph 1.11 has the k form + a lower form seen nowhere else where d·n is needed; the i of “night” is not written'),
    ('dreary', 'spell', 'y → ee; a crossed-out glyph (1.17) sits inside the word and the note “combine these” joins the two halves'),
    ('while', 'ok', ''), ('I', 'ok', ''), ('pondered,', 'ok', 'the next words “weak and” are not written'),
    ('weary,', 'spell', 'y → ee'),
    ('Over', 'ok', ''), ('many', 'spell', 'y → ee'), ('a', 'ok', ''), ('quaint', 'spell', 'qu → kw'),
    ('and', 'ok', ''), ('curious', 'spell', 'c → k'), ('volume', 'ok', ''), ('of', 'ok', ''),
    ('forgotten', 'ok', ''), ('lore—', 'ok', ''),
    ('While', 'ok', ''), ('I', 'ok', ''), ('nodded,', 'ok', ''), ('nearly', 'spell', 'y → ee'),
    ('napping,', 'ok', ''), ('suddenly', 'spell', 'y → ee'),
    ('(suddenly)', 'slip', 'the word is written twice; Poe has it once'),
    ('there', 'ok', ''), ('came', 'spell', 'c → k'), ('a', 'ok', ''), ('tapping,', 'ok', ''),
    ('As', 'ok', ''), ('of', 'slip', 'written “if” (vowel i, not o)'),
    ('some one', 'ok', 'written as one word'), ('gently', 'slip', 'written “getlee”: the n is missing (y → ee)'),
    ('rapping,', 'slip', 'written with t (“tapping”) instead of r'), ('rapping', 'slip', 'written with t (“tapping”) instead of r'),
    ('at', 'ok', ''), ('my', 'spell', 'written “mai”'), ('chamber', 'spell', 'ch → sh'),
    ('door.', 'slip', 'written “doer”: the second vowel glyph is e; a crossed-out glyph (9.10) fills the word gap before it'),
]
assert len(POE) == len(WORDS), (len(POE), len(WORDS))

def wtext(g):
    return ''.join('(✗)' if d.get('crossed') else d['read'] for d in g)

ROW_WORDS = defaultdict(list)
for i, g in enumerate(WORDS):
    ROW_WORDS[g[-1]['row'] if not g[-1].get('crossed') else g[0]['row']].append(i)

POEM = ["Once upon a midnight dreary, while I pondered, weak and weary,",
        "Over many a quaint and curious volume of forgotten lore—",
        "While I nodded, nearly napping, suddenly there came a tapping,",
        "As of some one gently rapping, rapping at my chamber door."]

glyphs = [d for d in T if d.get('code')]
NG = len(glyphs)
codecount = Counter(d['code'] for d in glyphs)

# ------------------------------------------------------------------ outputs
plain_rows = []
for r in range(1, 10):
    plain_rows.append(' '.join(wtext(WORDS[i]).replace('(✗)', '') for i in ROW_WORDS[r]))
open(os.path.join(HERE, 'decrypt.txt'), 'w').write(
    "r/Decoders 1v7ku9k — decrypt, one line per written row (writer's spelling; ? = unknown lower form)\n\n"
    + '\n'.join(plain_rows) + '\n\nSource: Edgar Allan Poe, "The Raven" (1845), stanza 1, lines 1-4:\n' + '\n'.join(POEM) + '\n')
keyjson = {
    'reading_order': 'first consonant (upper-right) + second consonant (lower-right) + vowel (left column)',
    'vowel': {f'{a}/{b}': v or '(none)' for (a, b), v in VOWEL.items()},
    'first_consonant': {k: v for k, v in TR.items()},
    'second_consonant': {k: v for k, v in BR.items()},
    'code_legend': 'glyph code = TL TR / BL BR (see index.html section 5)',
}
json.dump(keyjson, open(os.path.join(HERE, 'key.json'), 'w'), indent=1)

# ------------------------------------------------------------------ html parts
def answer_html():
    rows = []
    for r in range(1, 10):
        ws = []
        for i in ROW_WORDS[r]:
            g = WORDS[i]; kind = POE[i][1]
            t = E(wtext(g)).replace('(✗)', '<span class="x">✗</span>')
            if kind == 'slip': ws.append(f'<i title="{E(POE[i][2])}">{t}</i>')
            elif kind == 'spell': ws.append(f'<b title="{E(POE[i][2])}">{t}</b>')
            else: ws.append(t)
        rows.append(f'<div><span class="rn">{r}</span>{" ".join(ws)}</div>')
    return '\n'.join(rows)

def vowel_table():
    out = []
    names = {'a': 'A', 'e': 'E', 'i': 'I', 'o': 'O', 'u': 'U', '': 'no vowel'}
    desc = {('0', '0'): '0 over 0', ('0', '1'): '0 over 1', ('1', '0'): '1 over 0', ('0', '-'): '0 over –',
            ('-', '0'): '– over 0', ('-', 'x'): '– over ×'}
    for (a, b), v in VOWEL.items():
        cells = [d for d in glyphs if (d['TL'], d['BL']) == (a, b)]
        plain = [d for d in cells if d['TR'] == 'A' and d['BR'] == 'a']
        ex = (plain or cells)[:3]
        out.append(f'<tr><td class="L">{names[v]}</td><td>{part_svg("V", (a, b))}</td><td>{desc[(a, b)]}</td>'
                   f'<td class="n">{len(cells)}</td><td class="n">{len(plain)}</td><td class="crops">{"".join(crop(d) for d in ex)}</td></tr>')
    return '\n'.join(out)

def cons_rows(table, formmap, kind, field):
    out = []
    order = sorted(table, key=lambda k: (table[k] == '', table[k] in ('?',), table[k], k))
    for k in order:
        v = table[k]
        cells = [d for d in glyphs if d[field] == k]
        if not cells: continue
        words = Counter(wtext(WORDS[d['word'] - 1]) for d in cells)
        wl = ', '.join(f'{E(w)}' + (f' ×{n}' if n > 1 else '') for w, n in words.most_common())
        if k in ('A', 'a'): lab = '<span class="muted">none</span>'
        elif v == '?': lab = '<span class="unk">?</span>'
        else: lab = v
        fid = formmap[k]
        note = ''
        if k == '?': note = ' <span class="tag prob">ink blot</span>'
        if v == '?': note = ' <span class="tag prob">seen once</span>'
        out.append(f'<tr><td class="L">{lab}</td><td>{part_svg(kind, fid)}</td><td class="n"><code>{E(k)}</code></td>'
                   f'<td class="n">{len(cells)}</td><td class="crops">{"".join(crop(d) for d in cells[:4])}</td>'
                   f'<td class="what">{wl}{note}</td></tr>')
    return '\n'.join(out)

def full_key():
    lets = defaultdict(lambda: {'T': [], 'B': []})
    for k, v in TR.items():
        if v and v != '?' and k != '?': lets[v]['T'].append(k)
    for k, v in BR.items():
        if v and v != '?': lets[v]['B'].append(k)
    rows = []
    for ch in 'abcdefghijklmnopqrstuvwxyz':
        if ch in 'aeiou':
            a, b = VCODE[ch]
            n = sum(1 for d in glyphs if (d['TL'], d['BL']) == (a, b))
            rows.append(f'<tr><td class="L">{ch.upper()}</td><td>vowel</td><td>{part_svg("V", (a, b), 34)}</td><td></td><td class="n">{n}</td><td class="what">left column {a} over {b}</td></tr>')
            continue
        t = lets[ch]['T']; b = lets[ch]['B']
        if not t and not b:
            why = {'c': 'never used: written k (kurious, kame, kwaint) or s (onse)', 'q': 'never used: “quaint” is written kwaint',
                   'x': 'not in the text', 'y': 'never used: final -y is written ee, “my” is written mai',
                   'j': 'not in the text', 'z': 'not in the text'}.get(ch, 'not in the text')
            rows.append(f'<tr class="unseen"><td class="L">{ch.upper()}</td><td>—</td><td></td><td></td><td class="n">0</td><td class="what">{why}</td></tr>')
            continue
        ts = ''.join(part_svg('T', TR_FORM[k], 34) for k in t)
        bs = ''.join(part_svg('B', BR_FORM[k], 34) for k in b)
        n = sum(1 for d in glyphs if d['TR'] in t) + sum(1 for d in glyphs if d['BR'] in b)
        rows.append(f'<tr><td class="L">{ch.upper()}</td><td>consonant</td><td>{ts or "<span class=muted>—</span>"}</td>'
                    f'<td>{bs or "<span class=muted>—</span>"}</td><td class="n">{n}</td><td class="what">'
                    f'{"first: <code>" + ",".join(t) + "</code>" if t else ""} {"second: <code>" + ",".join(b) + "</code>" if b else ""}</td></tr>')
    return '\n'.join(rows)

def word_table():
    rows = []
    for i, g in enumerate(WORDS):
        parts = []
        for d in g:
            if d.get('crossed'):
                parts.append(f'<div class="wg">{crop(d, 52, " slip")}<div class="blk muted">✗</div><div class="cd">{d["id"]}</div></div>')
            else:
                parts.append(f'<div class="wg">{crop(d, 52)}<div>{glyph_svg(d["TL"], d["TR"], d["BL"], d["BR"], 40)}</div>'
                             f'<div class="blk">{E(d["read"] or "∅")}</div><div class="cd">{E(d["code"])}</div></div>')
        poe, kind, note = POE[i]
        cls = {'ok': '', 'spell': ' spell', 'slip': ' slipw'}[kind]
        rows.append(f'<tr><td class="n">{i+1}</td><td class="n">{g[0]["row"]}</td><td><div class="wrow">{"".join(parts)}</div></td>'
                    f'<td class="rd{cls}">{E(wtext(g))}</td><td>{E(poe)}</td><td class="what">{E(note)}</td></tr>')
    return '\n'.join(rows)

def code_inventory():
    rows = []
    for code, n in sorted(codecount.items(), key=lambda kv: (-kv[1], kv[0])):
        cs = [d for d in glyphs if d['code'] == code]
        d0 = cs[0]
        rows.append(f'<tr><td><code>{E(code)}</code></td><td>{glyph_svg(d0["TL"], d0["TR"], d0["BL"], d0["BR"], 36)}</td>'
                    f'<td class="rd">{E(d0["read"] or "∅")}</td><td class="n">{n}</td><td class="crops">{"".join(crop(d, 44) for d in cs[:6])}</td></tr>')
    return '\n'.join(rows)

def viewer_svg():
    items = []
    for d in T:
        x0, y0, x1, y1 = d['box']
        cls = 'slip' if d.get('crossed') else ''
        lab = '✗' if d.get('crossed') else (d['read'] or '∅')
        tip = f"{d['id']}" + (f" · {d['code']} → {d['read'] or 'no letters'} · word “{wtext(WORDS[d['word']-1])}”" if d.get('code') else ' · crossed out by the writer')
        items.append(f'<rect class="{cls}" x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" data-tip="{E(tip)}"/>'
                     f'<text class="{cls}" x="{(x0+x1)/2:.0f}" y="{y1-14}" text-anchor="middle">{E(lab)}</text>')
    return f'<svg viewBox="0 0 {IW} {IH}" preserveAspectRatio="none">{"".join(items)}</svg>'

# --------------------------------------------------------- data for the JS
JS_DATA = {
    'forms': FORMS, 'big': {k: [BIG[k](27), BIG[k](73)] for k in BIG},
    'vowel': {v: list(k) for k, v in VOWEL.items() if v},
    'none': ['-', 'x'],
    'first': {v: TR_FORM[k] for k, v in TR.items() if v and v != '?' and k != '?'},
    'second': {v: BR_FORM[k] for k, v in BR.items() if v and v != '?'},
    'tr': {k: v for k, v in TR.items()}, 'br': {k: v for k, v in BR.items()},
    'trform': TR_FORM, 'brform': BR_FORM,
}

n_words = len(WORDS)
spell_n = sum(1 for p in POE if p[1] == 'spell')
slip_n = sum(1 for p in POE if p[1] == 'slip')
type_n = len(codecount)

CSS = r"""
:root{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
  --accent:#7b3f8c;--blue:#2a6f97;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;
  --bad:#b42318;--bad-soft:#fde4e1;--hl:#fde68a;--glyph:#1d2b6b;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
@media (prefers-color-scheme:dark){:root{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;
  --soft:#22272c;--accent:#d7a6e4;--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018;
  --bad:#f08a80;--bad-soft:#3b1d1a;--hl:#6b5512;--glyph:#9fb4ff}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main{max-width:1100px;margin:0 auto;padding:0 22px}
header{padding-top:28px}
h1{font-size:27px;margin:0 0 4px;letter-spacing:-.01em}
h2{font-size:21px;margin:0 0 10px}
h3{font-size:16px;margin:18px 0 6px}
section{margin-top:42px}
a{color:var(--blue)}
.sub{color:var(--muted);font-size:14px}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}
.muted{color:var(--muted)} .small{font-size:13px}
code{background:var(--soft);padding:1px 5px;border-radius:4px;font-size:13.5px;font-family:var(--mono)}
nav.toc{margin-top:18px;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 16px;font-size:14px}
nav.toc ol{margin:4px 0;padding-left:22px;columns:2;column-gap:30px}
@media (max-width:700px){nav.toc ol{columns:1}}
.answer{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 20px;font:600 19px/1.85 Georgia,"Times New Roman",serif;letter-spacing:.02em}
.answer .rn{display:inline-block;width:26px;color:var(--muted);font:400 12px var(--mono)}
.answer b{color:var(--blue);font-weight:600} .answer i{color:var(--warn);font-style:normal;text-decoration:underline dotted}
.answer .x{color:var(--bad)}
.poem{font:italic 17px/1.7 Georgia,serif;background:var(--soft);border-radius:8px;padding:10px 18px;margin-top:10px}
.cn{background:var(--warn-soft);border-left:4px solid var(--warn);padding:10px 14px;border-radius:4px;font-size:14px;margin-top:16px}
.ok{background:var(--good-soft);border-left:4px solid var(--good);padding:10px 14px;border-radius:4px;font-size:14px;margin-top:16px}
table{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden;font-size:14px}
th,td{padding:5px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
th{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em;vertical-align:bottom}
tr:last-child td{border-bottom:0}
td.L{font:700 19px var(--mono);color:var(--accent);text-align:center;width:44px}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
td.what{font-size:13.5px}
td.rd{font-weight:600;color:var(--accent);white-space:nowrap;font-family:var(--mono)}
td.rd.spell{color:var(--blue)} td.rd.slipw{color:var(--warn)}
td.crops{line-height:0}
tr.unseen td{color:var(--muted)}
.unk{color:var(--warn)}
.tag{display:inline-block;font-size:11px;border-radius:4px;padding:0 5px;margin-left:6px;vertical-align:1px}
.tag.prob{background:var(--warn-soft);color:var(--warn);border:1px solid var(--warn)}
svg.gl{vertical-align:middle;color:var(--glyph)}
svg.gl line,svg.gl ellipse{fill:none;stroke:currentColor;stroke-width:4.2;stroke-linecap:round}
svg.gl ellipse.fill{fill:currentColor;stroke:none}
svg.gl rect.ghost{fill:var(--soft);stroke:none;opacity:.8}
.crop{display:inline-block;background-image:url(source/gbs9f7cc1ofh1.jpg);background-repeat:no-repeat;border:1px solid var(--line);border-radius:3px;margin:2px;vertical-align:middle}
.crop.slip{outline:2px solid var(--warn)}
.wrow{display:flex;gap:4px;flex-wrap:wrap}
.wg{text-align:center;line-height:1.1}
.wg .blk{font:700 14px var(--mono);color:var(--accent)}
.wg .cd{font:10.5px var(--mono);color:var(--muted)}
/* anatomy */
.anat{display:flex;gap:26px;flex-wrap:wrap;align-items:center;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 18px}
.anat svg.big{width:220px;height:220px}
.anat .zone{font-size:14px}
.anat .zone div{margin:6px 0}
.sw{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-1px}
/* viewer */
.viewer{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px}
.vbar{display:flex;flex-wrap:wrap;gap:14px;align-items:center;font-size:14px;margin:0 4px 8px}
.vwrap{position:relative;overflow:hidden;border-radius:6px}
.vwrap img{display:block;width:100%;height:auto}
.vwrap svg{position:absolute;left:0;top:0;width:100%;height:100%}
.vwrap rect{fill:transparent;stroke:#d62828;stroke-width:4;opacity:0;cursor:pointer}
.vwrap.boxes rect{opacity:.7}
.vwrap rect.slip{stroke:#e09f00}
.vwrap rect.hl{opacity:1;fill:rgba(255,214,0,.3)}
.vwrap text{font:700 58px var(--mono);fill:#c1121f;paint-order:stroke;stroke:#fff;stroke-width:11px;pointer-events:none;display:none}
.vwrap.letters text{display:block}
.vwrap text.slip{fill:#b06d00}
#tip{position:fixed;pointer-events:none;background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:5px 9px;font-size:13px;box-shadow:0 2px 10px rgba(0,0,0,.15);display:none;z-index:10;max-width:420px}
/* tools */
.tool{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin-top:12px}
.tool textarea{width:100%;min-height:64px;font:14px var(--mono);padding:8px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink)}
.tool .out{margin-top:10px;display:flex;flex-wrap:wrap;gap:12px 18px;align-items:flex-end}
.tool .word{display:flex;gap:2px;align-items:flex-end}
.tool .cellbox{text-align:center;font:11px var(--mono);color:var(--muted)}
.tool .cellbox.miss svg{outline:2px dashed var(--warn);outline-offset:-2px}
.tool .dec{font:600 17px var(--mono);color:var(--accent);margin-top:8px;white-space:pre-wrap}
.tool label{font-size:14px;margin-right:14px}
ol.steps li{margin:6px 0}
"""

JS = r"""
const D = __DATA__;
const NS='http://www.w3.org/2000/svg';
function prim(p,dy){dy=dy||0;
  if(p[0]==='o')return `<ellipse cx="${p[1]}" cy="${p[2]+dy}" rx="${p[3]}" ry="${p[4]}"/>`;
  if(p[0]==='l')return `<line x1="${p[1]}" y1="${p[2]+dy}" x2="${p[3]}" y2="${p[4]+dy}"/>`;
  if(p[0]==='x'){const x=p[1],y=p[2]+dy,s=p[3];return `<line x1="${x-s}" y1="${y-s}" x2="${x+s}" y2="${y+s}"/><line x1="${x+s}" y1="${y-s}" x2="${x-s}" y2="${y+s}"/>`;}
  if(p[0]==='b')return `<ellipse class="fill" cx="${p[1]}" cy="${p[2]+dy}" rx="${p[3]}" ry="${p[4]}"/>`;
  return '';}
function glyph(tl,bl,tf,bf,size,missing){
  let s=D.big[tl][0].map(p=>prim(p)).join('')+D.big[bl][1].map(p=>prim(p)).join('');
  s+=(D.forms[tf]||[]).map(p=>prim(p)).join('');
  s+=(D.forms[bf]||[]).map(p=>prim(p,46)).join('');
  (missing||[]).forEach(m=>{const y=m.pos==='T'?8:54;
    s+=`<rect x="48" y="${y}" width="46" height="38" fill="none" stroke="currentColor" stroke-dasharray="4 3" stroke-width="2"/><text x="71" y="${y+28}" text-anchor="middle" font-size="26" fill="currentColor" stroke="none">${m.ch}</text>`;});
  return `<svg class="gl" viewBox="0 0 100 100" width="${size}" height="${size}">${s}</svg>`;}
// ---------- viewer
const vw=document.getElementById('vwrap'), tip=document.getElementById('tip');
document.getElementById('cbBoxes').onchange=e=>vw.classList.toggle('boxes',e.target.checked);
document.getElementById('cbLetters').onchange=e=>vw.classList.toggle('letters',e.target.checked);
vw.querySelectorAll('rect').forEach(r=>{
  r.addEventListener('mousemove',e=>{tip.style.display='block';tip.textContent=r.dataset.tip;tip.style.left=(e.clientX+14)+'px';tip.style.top=(e.clientY+12)+'px';r.classList.add('hl');});
  r.addEventListener('mouseleave',()=>{tip.style.display='none';r.classList.remove('hl');});});
// ---------- encoder
const VOW='aeiou';
function respell(w){
  w=w.replace(/qu/g,'kw').replace(/ck/g,'k').replace(/ch/g,'sh').replace(/ph/g,'f').replace(/x/g,'ks');
  w=w.replace(/c(?=[eiy])/g,'s').replace(/c/g,'k');
  if(/^[^aeiou]+y$/.test(w)) w=w.slice(0,-1)+'ai';          // my -> mai
  w=w.replace(/([^aeiou])y$/,'$1ee');                       // dreary -> drearee
  return w;}
function blocks(w){                     // greedy: up to two consonants, then a vowel if one follows
  const out=[];let i=0;
  while(i<w.length){const c=[];
    while(i<w.length&&!VOW.includes(w[i])&&c.length<2){c.push(w[i]);i++;}
    let v='';
    if(i<w.length&&VOW.includes(w[i])){v=w[i];i++;}
    out.push({c,v});}
  return out;}
function encode(){
  const raw=document.getElementById('encIn').value.toLowerCase();
  const rs=document.getElementById('encRespell').checked;
  const out=document.getElementById('encOut');out.innerHTML='';
  let codes=[];
  raw.split(/[^a-z]+/).filter(Boolean).forEach(w0=>{
    const w=rs?respell(w0):w0;
    const wd=document.createElement('div');wd.className='word';
    const wc=[];
    blocks(w).forEach(b=>{
      const vv=b.v?D.vowel[b.v]:D.none;
      const miss=[];
      let tf='none_T',bf='none_B',tc='A',bc='a';
      if(b.c[0]){ if(D.first[b.c[0]]){tf=D.first[b.c[0]];tc=Object.keys(D.trform).find(k=>D.trform[k]===tf&&D.tr[k]===b.c[0]);} else {tf='';miss.push({pos:'T',ch:b.c[0]});tc='?';} }
      if(b.c[1]){ if(D.second[b.c[1]]){bf=D.second[b.c[1]];bc=Object.keys(D.brform).find(k=>D.brform[k]===bf);} else {bf='';miss.push({pos:'B',ch:b.c[1]});bc='?';} }
      const cb=document.createElement('div');cb.className='cellbox'+(miss.length?' miss':'');
      cb.innerHTML=glyph(vv[0],vv[1],tf,bf,46,miss)+'<div>'+(b.c.join('')+b.v)+'</div>';
      wd.appendChild(cb);
      wc.push(`${vv[0]}${tc}/${vv[1]}${bc}`);});
    out.appendChild(wd);codes.push(wc.join(' '));});
  document.getElementById('encCodes').textContent=codes.join(' | ');}
document.getElementById('encIn').addEventListener('input',encode);
document.getElementById('encRespell').addEventListener('change',encode);
encode();
// ---------- decoder
function decode(){
  const txt=document.getElementById('decIn').value;
  const words=txt.split('|');const out=[];
  words.forEach(w=>{let s='';
    w.trim().split(/\s+/).filter(Boolean).forEach(tok=>{
      const m=tok.match(/^(.)(.)\/(.)(.+)$/);
      if(!m){s+='[?]';return;}
      const key=m[1]+'|'+m[3];
      const vmap={'0|0':'a','0|1':'e','1|0':'i','0|-':'o','-|0':'u','-|x':''};
      const v=vmap[key];const t=D.tr[m[2]];const b=D.br[m[4]];
      s+=(t===undefined?'[?]':t)+(b===undefined?'[?]':b)+(v===undefined?'[?]':v);});
    out.push(s);});
  document.getElementById('decOut').textContent=out.join(' ');}
document.getElementById('decIn').addEventListener('input',decode);
decode();
"""

def anatomy():
    # example glyph: 0C/1h  (o? no: "nse" from ONSE) drawn big with coloured zones
    zones = ('<rect x="2" y="2" width="42" height="96" rx="4" fill="#7b3f8c" opacity=".10"/>'
             '<rect x="46" y="2" width="52" height="47" rx="4" fill="#2a6f97" opacity=".12"/>'
             '<rect x="46" y="51" width="52" height="47" rx="4" fill="#2f7d4f" opacity=".12"/>')
    inner = glyph_svg('0', 'C', '1', 'h', 220, 'gl big')
    inner = inner.replace('viewBox="0 0 100 100" width="220" height="220">', 'viewBox="0 0 100 100" width="220" height="220">' + zones, 1)
    cell = next(d for d in glyphs if d['id'] == '1.2')
    return f'''<div class="anat">{inner}
<div>{crop(cell, 150)}<div class="small muted" style="text-align:center">cell 1.2 on the photo</div></div>
<div class="zone">
<div><span class="sw" style="background:#7b3f8c55"></span><b>Left column, two big marks</b> = the vowel. Here <b>0 over 1 = E</b>.</div>
<div><span class="sw" style="background:#2a6f9755"></span><b>Upper right</b> = first consonant. Here the 2×2 <code>0 – / 0 0</code> = <b>N</b>.</div>
<div><span class="sw" style="background:#2f7d4f55"></span><b>Lower right</b> = second consonant. Here <code>0 – | 0 1</code> = <b>S</b>.</div>
<div>Read consonant, consonant, vowel: <b>N·S·E</b>. After the vowel-only glyph <b>O</b> (0 over –, nothing on the right) the word reads <b>onse</b> = “once”.</div>
<div class="muted small">A small × above the stroke (upper right) or above the 0 (lower right) means “no consonant here”: that is the plain form of
the five vowels A E I O U. The pair <b>– over ×</b> means “no vowel”, which is how a consonant at the end of a word is written (upo<b>n</b>, kurious, an<b>d</b>).</div>
</div></div>'''

html_out = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>“Wanted to give a challenge to yall” — a syllable-block script spelling Poe's The Raven</title>
<style>{CSS}</style></head><body>
<header>
<h1>“Wanted to give a challenge to yall”</h1>
<div class="sub">r/Decoders post <a href="https://www.reddit.com/r/Decoders/comments/1v7ku9k/wanted_to_give_a_challenge_to_yall/">1v7ku9k</a>
by u/Aleeeeeeeeeeeeeeeee2, 27 July 2026 (cross-posted to r/Cipher as
<a href="https://www.reddit.com/r/Cipher/comments/1v7ks70/i_wanted_to_make_a_quite_hard_cipher/">1v7ks70</a> “I wanted to make a quite hard Cipher”, same photo).
Decoded 29 December 2026.</div>
<div class="status">SOLVED: a home-made syllable-block script. The text is the opening of Edgar Allan Poe's “The Raven”, spelled by ear</div>
<nav class="toc"><b>Contents</b>
<ol>
<li><a href="#decrypt">The decrypt</a></li>
<li><a href="#post">The post and the people</a></li>
<li><a href="#anatomy">How one glyph is read</a></li>
<li><a href="#viewer">Interactive photo</a></li>
<li><a href="#key">The key</a></li>
<li><a href="#words">Word by word</a></li>
<li><a href="#slips">Respellings and copying slips</a></li>
<li><a href="#how">How it was solved</a></li>
<li><a href="#inventory">Glyph inventory</a></li>
<li><a href="#tools">Encoder / decoder</a></li>
<li><a href="#type">Cipher type and the generator collection</a></li>
<li><a href="#files">Files</a></li>
</ol></nav>
</header>
<main>

<section id="decrypt">
<h2>1. The decrypt</h2>
<p>One line per written row, in the writer's own spelling. <b style="color:var(--blue)">Blue</b> = deliberate spelling by sound
(“a few alterations to spelling”); <span style="color:var(--warn)">amber, dotted</span> = a copying slip or a departure from the poem;
<span style="color:var(--bad)">✗</span> = a glyph the writer crossed out. Hover a word for the note.</p>
<div class="answer">{answer_html()}</div>
<p>This is the first four lines of stanza 1 of <a href="https://en.wikisource.org/wiki/The_Raven_(Poe)">“The Raven”</a> by Edgar Allan Poe (1845; public domain):</p>
<div class="poem">{"<br>".join(E(l) for l in POEM)}</div>
<p>All {NG} glyphs ({n_words} written words) decode with one fixed key. {spell_n} words are respelled by sound and {slip_n} carry slips
(two glyphs are crossed out on the sheet). The writer skipped “weak and” in line 1 and wrote “suddenly” twice.
One glyph (1.11, in <i>midnight</i>) has a lower-right form that appears nowhere else, so its letter cannot be checked.</p>
</section>

<section id="post">
<h2>2. The post and the people</h2>
<ul>
<li><b>Poster:</b> u/Aleeeeeeeeeeeeeeeee2, r/Decoders, 27 July 2026: “It's in plain English asides from a few alterations to spelling.
Please tell me how I did because it's my first time.” Same photo and nearly the same text 2.5 minutes earlier on r/Cipher (no replies there).</li>
<li><b>The sheet:</b> one photo (<code>gbs9f7cc1ofh1.jpg</code>, 3479×1960) of blue-pen marks on graph paper: nine rows, one glyph per large square, empty squares between words.
A heading at top left is cut off by the photo edge. At top right the writer wrote “combine these” with a double arrow over a crossed-out glyph in row 1.</li>
<li><b>u/hexedVine:</b> “my brain hurts just looking at this, but honestly it looks so cool”.</li>
<li><b>u/Fantastic_Cause_6877</b> offered “IF YOURE ABLE THEN YOU SHOULD COMBINE THE TWO MESSAGES TO FIND THE ANSWER”.
The poster replied: “No unfortunately that's not it. If you're using AI, it's probably got it wrong because I made a spelling mistake and had to cross out one and put instructions to combine them above it.”
That reply explains the “combine these” note: the arrow joins the two halves of <i>drea✗ree</i> (“dreary”).</li>
<li><b>u/the_pauza:</b> “It's 3 am I'm dying and now I stumbled across ancient hieroglyphs from Minecraft... I think il go to sleep”.</li>
<li>No solution was posted in either thread (comments checked through the PullPush archive, saved in <code>source/reddit_thread.json</code>).</li>
</ul>
</section>

<section id="anatomy">
<h2>3. How one glyph is read</h2>
{anatomy()}
<p>Each square holds one written <b>syllable block</b> of up to two consonants followed by a vowel, the way Korean Hangul packs letters into blocks.
Words are split greedily: take up to two consonants, then a vowel if one follows (<i>for·rgo·tte·n</i> → fo, rgo, tte, n).
A vowel that follows another vowel gets its own vowel-only block (<i>ku·ri·o·u·s</i>, <i>ne·a·rle·e</i>).
Letter pairs such as wh, th, sh, gh and ng are simply the two consonants in one block (<b>whi</b>le, <b>the</b>re, <b>sha</b>mber, mi·<b>gh</b>·t, nappi<b>ng</b>).</p>
</section>

<section id="viewer">
<h2>4. Interactive photo</h2>
<div class="viewer">
<div class="vbar"><label><input type="checkbox" id="cbBoxes"> cell boxes</label>
<label><input type="checkbox" id="cbLetters" checked> decoded blocks</label>
<span class="muted small">Hover a square for its cell number, transcription code and reading. Amber = crossed out by the writer.</span></div>
<div class="vwrap letters" id="vwrap"><img src="{IMG}" alt="the posted sheet">{viewer_svg()}</div>
</div>
<div id="tip"></div>
</section>

<section id="key">
<h2>5. The key</h2>
<h3>5a. Vowel: the two big marks in the left column</h3>
<table><tr><th></th><th>marks</th><th>top / bottom</th><th class="n">glyphs</th><th class="n">plain</th><th>examples (plain vowel glyphs first)</th></tr>
{vowel_table()}</table>
<p class="small muted">“Plain” = nothing on the right (× over –, × over 0), i.e. the vowel written alone. The five plain vowels are the
single-letter words <b>A</b> (rows 1, 3, 7) and <b>I</b> (rows 2, 5), which was the first foothold.
“No vowel” never occurs plain, as expected, since a block with no vowel and no consonant would be empty.</p>

<h3>5b. First consonant: the upper-right quarter</h3>
<table><tr><th></th><th>form</th><th class="n">code</th><th class="n">uses</th><th>examples</th><th>words</th></tr>
{cons_rows(TR, TR_FORM, 'T', 'TR')}</table>

<h3>5c. Second consonant: the lower-right quarter</h3>
<table><tr><th></th><th>form</th><th class="n">code</th><th class="n">uses</th><th>examples</th><th>words</th></tr>
{cons_rows(BR, BR_FORM, 'B', 'BR')}</table>
<p class="small muted">The two positions use different forms for the same letter, except W and S, which look the same in both.
Some forms come in families: a 2×2 of 0s and dashes (N, R, P), 0 beside a backslash (L, M, T), 0 beside a slash (G, F, W), and so on.
No rule that would generate the shapes was found; they look like an invented table.</p>

<h3>5d. Full key, letter by letter</h3>
<table><tr><th></th><th></th><th>as first consonant</th><th>as second consonant</th><th class="n">uses</th><th>notes</th></tr>
{full_key()}</table>
<p class="small muted">Letters with no form are absent from the text. C, Q and Y look avoided on purpose: the writer spells by sound
(kurious, kame, kwaint, onse, drearee, mai). H and B occur only as second consonants, so their first-position forms are unknown.
The lower form <code>c</code> (– / 1 with a slash, cell 1.11) occurs once and is marked “?”.</p>
<p class="small">Transcription codes: a glyph is written <code>TL TR/BL BR</code>. TL and BL are the big marks (<code>0</code>, <code>1</code>, <code>-</code>, <code>x</code>).
TR is a capital letter for the upper-right form and BR a small letter for the lower-right form; <code>A</code> and <code>a</code> mean “none”.
For example, <code>0C/1h</code> is the glyph above (vowel 0 over 1 = e, first consonant C = n, second consonant h = s → “nse”).</p>
</section>

<section id="words">
<h2>6. Word by word</h2>
<table><tr><th class="n">#</th><th class="n">row</th><th>glyphs (photo crop, clean drawing, block, code)</th><th>written</th><th>Poe</th><th>note</th></tr>
{word_table()}</table>
</section>

<section id="slips">
<h2>7. Respellings and copying slips</h2>
<h3>Spelling by sound (deliberate)</h3>
<ul>
<li><b>c → k / s:</b> <i>kurious</i>, <i>kame</i>, <i>kwaint</i> (qu → kw), <i>onse</i>. No C or Q form is used anywhere.</li>
<li><b>-y → ee:</b> <i>drearee</i>, <i>wearee</i>, <i>manee</i>, <i>nearlee</i>, <i>suddenlee</i>, <i>getlee</i>; <b>my → mai</b>. No Y form is used.</li>
<li><b>ch → sh:</b> <i>shamber</i>.</li>
</ul>
<h3>Slips and departures from the poem</h3>
<ul>
<li><b>midnight</b> (1.10–1.13) reads <i>mi · k? · gh · t</i>. Cell 1.11 has the K form in the first-consonant slot and a lower-right form (– and 1 split by a slash) found nowhere else.
“midnight” needs d·n there, and the i of “night” is not written. This is probably a slip; the unknown lower form may be N.</li>
<li><b>drea✗ree</b>: cell 1.17 is scribbled out. The writer's “combine these” arrow joins 1.16 (<i>a</i>) and 1.18 (<i>re</i>), as the poster said in the thread.</li>
<li>Line 1's <b>“weak and”</b> is not written: <i>while I pondered wearee</i>.</li>
<li><b>suddenlee</b> is written twice in a row (cells 6.5–6.8 and 6.10–6.13 are identical).</li>
<li><b>“As of”</b> is written <i>as if</i> (cell 7.13 has 1 over 0 = i, not 0 over – = o).</li>
<li><b>gently</b> is written <i>getlee</i>: the blocks are ge · tl · e · e, with no N.</li>
<li><b>“rapping, rapping”</b> is written <i>tapping tapping</i> (T form in cells 8.11 and 8.15; the R form is a different 2×2).</li>
<li><b>door</b> is written <i>doer</i> (cell 9.12 has 0 over 1 = e). The scribbled cell 9.10 stands in the word gap before it.</li>
<li>Ink blots: 3.3 (an R form over-inked, read from context in <i>over</i>), 4.15 (a blot beside a clear R form in <i>forgotten</i>), 9.7 (a solid blot in the vowel column; the lower 0 and the reading <i>sha</i>mber show it is A).</li>
</ul>
</section>

<section id="how">
<h2>8. How it was solved</h2>
<ol class="steps">
<li><b>Cutting the sheet.</b> The glyphs sit one per large graph-paper square (about 186 px). The ruled lines and a fitted column grid per row cut the photo into {len(T)} cells.
That gave {NG} glyphs and 2 crossed-out cells, with empty squares as word gaps.</li>
<li><b>Too many shapes for one letter per glyph.</b> A full transcription gave {type_n} different glyphs among {NG}, about twice what any English text of that length has.
So a glyph could not be one letter of a simple substitution.</li>
<li><b>Structure.</b> The left column always holds two big marks, and only six (top, bottom) pairs occur: 0/0, 0/1, 1/0, 0/–, –/0 and –/×.
The right side holds small clusters; × over – (upper) and × over 0 (lower) are by far the commonest.
An additive model (letter = left pair + upper form + lower form, mod 26) annealed to junk and was dropped.</li>
<li><b>The vowel idea.</b> The glyphs with nothing on the right cover five of the six left pairs. Two of them stand alone as one-letter words (A and I).
Their counts (9, 9, 5, 5, 2) match the English vowel shares A, E, I, O, U. The sixth pair, –/×, never appears plain.
That fits “no vowel” if each glyph is a syllable: consonant(s) on the right, vowel on the left.</li>
<li><b>Words fall out.</b> Under that reading, row 4 starts <i>?u ?i o u ?</i> and row 1 has <i>u ?o ?</i> after a two-glyph word <i>o ?e</i>.
That suggested <i>curious</i>, <i>upon</i> and <i>once</i>, then <i>volume of forgotten</i>, which is Poe's “quaint and curious volume of forgotten lore”.
With The Raven as a crib, every remaining consonant form was pinned down. All {NG} glyphs then decode with one key, apart from the slips listed above.</li>
</ol>
<p class="small muted">Scripts: <code>work/cells.py</code> (cell crops), <code>work/make_transcription.py</code>, <code>work/addsolve.py</code> (the rejected additive model, kept for the record),
<code>work/lm.py</code> (4-gram English scorer), <code>work/key.py</code>.</p>
</section>

<section id="inventory">
<h2>9. Glyph inventory</h2>
<p>All {type_n} different glyphs, commonest first, with their reading. The variety comes from combining six vowel marks with 15 upper and 12 lower forms.
The writer did not use homophones.</p>
<table><tr><th>code</th><th>drawn</th><th>block</th><th class="n">n</th><th>on the photo</th></tr>
{code_inventory()}</table>
</section>

<section id="tools">
<h2>10. Encoder / decoder</h2>
<div class="tool">
<b>Encoder</b>: type English. Each word is split into blocks (up to two consonants, then a vowel) and drawn with the key.
Letters that have no attested form in that slot are drawn as a dashed box with the letter inside.
<div style="margin:8px 0"><label><input type="checkbox" id="encRespell" checked> respell by sound like the writer (c → k/s, qu → kw, ch → sh, -y → ee, my → mai)</label></div>
<textarea id="encIn">Quoth the Raven nevermore</textarea>
<div class="out" id="encOut"></div>
<div class="small muted" style="margin-top:8px">codes: <code id="encCodes"></code></div>
</div>
<div class="tool">
<b>Decoder</b>: paste transcription codes (<code>TL TR/BL BR</code>, glyphs separated by spaces, words by <code>|</code>). Prefilled with row 1.
<textarea id="decIn">0A/-a 0C/1h | -A/0a 0E/-a -C/xa | 0A/0a | 1F/0a -B/xc -I/xb -G/xa | 0L/1i 0A/0a 0D/1a 0A/1a</textarea>
<div class="dec" id="decOut"></div>
</div>
</section>

<section id="type">
<h2>11. Cipher type and the generator collection</h2>
<p><b>Type:</b> a featural <b>syllable-block script</b> (an abugida laid out like Hangul). Each square is one block: vowel marks on the left,
first and second consonant on the right, read consonant–consonant–vowel. On top of that, English is respelled by sound.
Inside the blocks it is a fixed substitution, with no key beyond the symbol table.</p>
<p>The <a href="https://github.com/doranchak/kryptos/tree/main/ciphers/cipher-generator">kryptos cipher-generator</a> had syllable-<i>code</i> ciphers
(digit codes for common trigrams and digraphs, the ACA syllabary) and symbol alphabets, but nothing that packs letters into consonant–consonant–vowel blocks.
It now has <code>coll_syllable_block_script</code>: “Syllable-Block Script (CCV blocks, Hangul-style)”. Each block is written in the same <code>TL TR/BL BR</code> code used in this report, with blocks separated by spaces and words by <code>|</code>.
There are two tables: <b>raven</b>, this writer's own forms (consonants the writer never used get the spare codes, and the unidentified lower form <code>c</code> reads as “?”), and <b>keyed</b>, where a keyword shuffles all three slot tables.
With the raven table, <code>ONSE UPON A</code> comes out as <code>0A/-a 0C/1h | -A/0a 0E/-a -C/xa | 0A/0a</code>, which is row 1 of the photo. The generator has no respelling step, since that would make round trips lossy: respell by hand first, or use the encoder above.
The collection's type index lists it as <code>new:syllable-block-script</code> + <code>invented-script</code>.</p>
</section>

<section id="files">
<h2>12. Files</h2>
<ul>
<li><code>index.html</code>: this report (built by <code>build_report.py</code>).</li>
<li><code>decrypt.txt</code>: the reading, row by row, plus Poe's lines.</li>
<li><code>key.json</code>: the key (vowel pairs, first/second consonant forms).</li>
<li><code>transcription.json</code>: all {len(T)} cells with photo boxes, codes, readings and word numbers.</li>
<li><code>source/gbs9f7cc1ofh1.jpg</code>: the posted photo. <code>source/reddit_thread.json</code>: both posts and the four comments.</li>
<li><code>work/</code>: <code>trans.txt</code> and <code>cellmap.txt</code> (the hand transcription), <code>key.py</code>, <code>make_transcription.py</code>,
<code>cells.py</code>, <code>parse.py</code>, <code>lm.py</code>, <code>addsolve.py</code>.</li>
</ul>
</section>
<p class="small muted" style="margin:40px 0 30px">Built by build_report.py.</p>
</main>
<script>{JS.replace('__DATA__', json.dumps(JS_DATA))}</script>
</body></html>
'''
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(html_out)
print('index.html', len(html_out), 'bytes;', NG, 'glyphs,', type_n, 'types,', n_words, 'words')
