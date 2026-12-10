"""Build index.html and results/ for the 'Lemko genealogy group' cipher letter.

Run from anywhere:  /opt/homebrew/bin/python3.11 -I work/build_report.py <folder>
Needs work/boxes.json (from work/boxes.py) and img/scan_enhanced.jpg.
"""
import sys, os, json, html
from collections import Counter

ROOT = sys.argv[1]
sys.path.insert(0, ROOT + '/work')
from transcription import LINES, SECOND_HAND, CURSIVE_TOP, SMUDGED

BOX = json.load(open(ROOT + '/work/boxes.json'))
IMG_W, IMG_H = 2048, 1488

# ---------------------------------------------------------------- glyph key
# Drawn approximations of each sign (viewBox 0 0 24 32, baseline y=26).
# 'p' = stroke paths, 'd' = dots (x, y).  'u' = rough Unicode look-alike for text copies.
GLYPHS = {
    'A': dict(p='M3 26H13V12 M17 26L20 15', d=[(21, 11)], u='⅃ı', desc='a ⅃ (base stroke with a riser at its right end) followed by a short dotted tick'),
    'B': dict(p='M8 6V26 M8 16H15', d=[(15, 11), (15, 21)], u='⊢:', desc='upright with a short bar to the right and dots beside it'),
    'D': dict(p='M9 7V26', d=[(15, 13), (15, 21)], u='|:', desc='straight upright with a colon beside it'),
    'E': dict(p='M18 10H8V26H18 M4 18H15', u='E', desc='a plain E, its middle bar often poking out to the left'),
    'F': dict(p='M9 27V10H19 M4 18H14', u='Ғ', desc='Γ with a bar across the stem (an F)'),
    'G': dict(p='M17 8C11 5 7 11 10 16C13 21 12 27 6 28', d=[(17, 22)], u='ʃ·', desc='long ʃ-like hook with a dot'),
    'H': dict(p='M6 9Q12 17.5 6 26 M18 9Q12 17.5 18 26', d=[(12, 14), (12, 21)], u=')·(', desc='back-to-back brackets )( with a dot or two between'),
    'I': dict(p='M6 13H17', d=[(9, 21)], u='‾.', desc='short level bar with a dot under it'),
    'J': dict(p='M5 10H18 M11.5 10V27', d=[(11.5, 5)], u='Ṫ', desc='T with a dot over it'),
    'K': dict(p='M8 7V26 M17 11L9 18L17 26', d=[(20, 21)], u='Ķ', desc='a K (upright plus angle) with a dot'),
    'L': dict(p='M10 8C9 16 8 25 13 26C16 27 18 25 19 23', d=[(16, 15)], u='ʅ·', desc='a stroke curling up at the foot (ɩ / ʅ) with a dot'),
    'M': dict(p='M3 12Q12 3 21 12 M6 14Q5 20 6 26 M12 14V26 M18 14Q19 20 18 26', u='m̂', desc='three short strokes under an arch'),
    'N': dict(p='M4 12Q11 4 18 12 M7 14Q6 20 7 26 M15 14Q16 20 15 26', u='n̂', desc='two short strokes under an arch'),
    'O': dict(p='M18 12C13 8 6 11 6 18C6 25 13 27 18 23', d=[(13, 17)], u='ϲ·', desc='open C with a dot inside'),
    'P': dict(p='M6 27L13 8', d=[(17, 12)], u='/·', desc='slanted stroke with a dot at its upper right'),
    'R': dict(p='M5 9Q12 17.5 5 26 M15 16Q16 21 15 26', d=[(15, 11)], u=')i', desc='a bracket ) followed by a dotted i'),
    'S': dict(p='M5 17H19', d=[(16, 11), (8, 23)], u='÷', desc='level bar with a mark above (right) and below (left), like a slanted ÷'),
    'T': dict(p='M4 26H19 M11.5 26V8', u='⊥', desc='upside-down T (⊥)'),
    'U': dict(p='M3 9Q5 13 8 13H16Q19 13 21 9 M8 13Q7 20 6 26 M16 13Q17 20 18 26', u='π', desc='π-like: two legs under a bar whose ends turn up like horns'),
    'V': dict(p='M6 13C6 8 16 8 15 14C14 19 8 22 6 26H17', d=[(20, 14)], u='2·', desc='a figure 2 with a dot'),
    'W': dict(p='M8 11V26 M15 11V26', d=[(5, 8), (11.5, 25)], u='!.ı', desc='two uprights with dots'),
    'X': dict(p='M8 10C16 8 19 17 13 22C10 24 7 23 7 21', d=[(11, 16)], u='ↄ·', desc='reversed c / ∂-like curl with a dot (one example only)'),
    'Y': dict(p='M7 8Q15 17.5 7 27', d=[(15, 12), (15, 19)], u=')·', desc='a single bracket ) with dots to its right'),
}
UNSEEN = 'CQZ'


def glyph_svg(ch, size=26, cls='g'):
    g = GLYPHS.get(ch)
    w = round(size * 24 / 32, 1)
    if not g:
        return f'<span class="gx" title="{ch}: no sign in the letter">{ch}</span>'
    dots = ''.join(f'<circle cx="{x}" cy="{y}" r="1.7"/>' for x, y in g.get('d', []))
    return (f'<svg class="{cls}" viewBox="0 0 24 32" width="{w}" height="{size}" aria-label="{ch}">'
            f'<path d="{g["p"]}"/>{dots}</svg>')


# ---------------------------------------------------------------- data
def line_data():
    out = []
    for lid, yc, words in LINES:
        boxes = BOX[lid]['boxes']
        k = 0; ws = []
        for wi, w in enumerate(words):
            if isinstance(w, tuple):
                ws.append(dict(clear=True, text=w[0], box=boxes[k]['box'])); k += 1
                continue
            gl = []
            for t in w:
                b = boxes[k]; k += 1
                assert b['ch'] == t[0]
                gl.append(dict(ch=t[0], box=b['box'], flag=b['flag']))
            ws.append(dict(clear=False, text=''.join(t[0] for t in w), glyphs=gl))
        out.append(dict(id=lid, yc=yc, words=ws))
    return out


DATA = line_data()
# signs drawn with another letter's sign: (line, word index, glyph index) -> sign actually drawn
DRAWN_AS = {('1.01', 3, 0): 'I'}
for L in DATA:
    for wi, w in enumerate(L['words']):
        if w['clear']:
            continue
        for gi, g in enumerate(w['glyphs']):
            g['sign'] = DRAWN_AS.get((L['id'], wi, gi), g['ch'])

# reading as the writer meant it (normalised), per line
READING = {
    '1.01': 'Miss Faith, pr. Joe.',
    '1.02': 'As there is no supper',
    '1.03': 'this week, but there',
    '1.04': 'will be next week,',
    '1.05': 'Bid is going to have',
    '1.06': 'one. I have got Jim on',
    '1.07': 'his ear. I told him that',
    '1.08': 'John was to see you',
    '1.09': 'last week and was',
    '1.10': 'up Monday night.',
    '1.11': 'You must not tell',
    '1.12': 'him any better,',
    '1.13': 'for he will ask you',
    '1.14': 'about it the',
    '1.15': 'first time he see[s]',
    '1.16': 'you. That is all.',
    '1.17': 'Don’t let Lamia see',
    '1.18': 'this.',
    '2.01': 'Oh. Line',
    '2.02': 'good by darlling',
    '2.03': 'x kiss for you',
}
NOTES = {
    '1.01': '“Miss” is ordinary cursive (the double s is a looped ß-like ligature). The 7th sign is the <b>I</b> sign (bar + dot), not the J used for Jim and John, so “Joe” rests on I standing for J; read with u/8cht as <i>pr.</i> = <i>per</i>, i.e. carried by Joe.',
    '1.02': 'The <i>is</i> sits on the vertical fold: only a trace of the I survives and the S is lost in the crease.',
    '1.05': '<b>GING</b> as written: there is no O sign between G and I (no room for one either). Read “going”.',
    '1.12': 'u/8cht could not read the word on the fold and guessed “before-hand”. The six signs are <b>B E T T E R</b>: “you must not tell him any better” = don’t set him straight.',
    '1.15': 'Only three signs, <b>SEE</b>: the writer left off the s.',
    '1.17': 'The A of the name lies in the fold (its base stroke and dot are visible), the M is three-legged, so <b>LAMIA</b> as u/8cht read it; the name is unusual and stays a little doubtful.',
    '2.01': 'u/8cht: “o,h. line”. The signs are O H, a full stop, then L I N E. “Line” was a common pet form of Caroline, Adeline or Pauline, and is perhaps the writer’s own name.',
    '2.02': '<b>DARLLING</b>: two L signs, as u/8cht noticed. The I is faint (its dot survives).',
    '2.03': 'The “x” is a plain kiss cross, outside the code.',
}

# ---------------------------------------------------------------- stats
cnt = Counter(g['ch'] for L in DATA for w in L['words'] if not w['clear'] for g in w['glyphs'] if g['ch'] != '.')
NSIGNS = sum(cnt.values())

# exemplar choice: unflagged first, prefer larger boxes
EX = {}
for L in DATA:
    for wi, w in enumerate(L['words']):
        if w['clear']:
            continue
        for gi, g in enumerate(w['glyphs']):
            if g['ch'] == '.':
                continue
            EX.setdefault(g['ch'], []).append(dict(line=L['id'], box=g['box'], flag=g['flag'], word=w['text'], sign=g['sign']))
for ch in EX:
    EX[ch].sort(key=lambda e: (e['flag'] != '', e['line']))

# ---------------------------------------------------------------- text results
os.makedirs(ROOT + '/results', exist_ok=True)
plain_lines = []
for L in DATA:
    plain_lines.append(L['id'] + '  ' + ' '.join(w['text'] for w in L['words']))
reading_txt = '\n'.join(f"{k}  {v}" for k, v in READING.items())
with open(ROOT + '/results/plaintext.txt', 'w') as f:
    f.write('# Letters as written, line by line (page.line). "Miss" and "x" are not enciphered.\n')
    f.write('\n'.join(plain_lines) + '\n')
    f.write('2.04  [smeared along the fold, unread]\n\n')
    f.write('# Normalised reading\n' + reading_txt + '\n\n')
    f.write('# Clear (not enciphered) writing\n')
    for lid, y, t, a, b in CURSIVE_TOP:
        f.write(f'{lid}  {t}\n')
    f.write('# Second hand, page 2 (vowel-to-digit code a1 e2 i3 o4 u5)\n')
    for lid, y, t, a, b in SECOND_HAND:
        f.write(f'{lid}  {t}\n')
with open(ROOT + '/results/key.txt', 'w') as f:
    f.write('# Plain letter -> sign (rough Unicode look-alike) : count in the letter : description\n')
    for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
        if ch in GLYPHS:
            g = GLYPHS[ch]
            f.write(f"{ch}  {g['u']:<4} {cnt.get(ch, 0):>3}  {g['desc']}\n")
        else:
            f.write(f"{ch}  --   {0:>3}  (does not occur)\n")
    f.write(f'\n{NSIGNS} enciphered letters, {len(cnt)} different signs; C, Q and Z never occur.\n')
    f.write('Line 1.01 writes the J of "Joe" with the I sign (counted above under J); the Ṫ sign itself occurs twice (Jim, John).\n')
with open(ROOT + '/results/transcription.txt', 'w') as f:
    f.write('# Sign-by-sign transcription with rough Unicode look-alikes (see key.txt); words separated by " / "\n')
    for L in DATA:
        parts = []
        for w in L['words']:
            if w['clear']:
                parts.append('«' + w['text'] + '»')
            else:
                parts.append(' '.join(GLYPHS[g['sign']]['u'] if g['sign'] in GLYPHS else g['sign'] for g in w['glyphs']))
        f.write(L['id'] + '  ' + ' / '.join(parts) + '\n')
json.dump(DATA, open(ROOT + '/results/glyph_boxes.json', 'w'), indent=0)

# ---------------------------------------------------------------- html pieces
def esc(s):
    return html.escape(s, quote=True)


def sprite(box, scale, cls='spr', title='', data=''):
    x0, y0, x1, y1 = box
    w, h = (x1 - x0) * scale, (y1 - y0) * scale
    return (f'<span class="{cls}" title="{esc(title)}" {data} style="width:{w:.0f}px;height:{h:.0f}px;'
            f'background-size:{IMG_W * scale:.0f}px {IMG_H * scale:.0f}px;'
            f'background-position:-{x0 * scale:.0f}px -{y0 * scale:.0f}px"></span>')


key_rows = []
for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
    if ch not in GLYPHS:
        key_rows.append(f'<tr class="unseen"><td class="L">{ch}</td><td>–</td><td class="muted">not in the letter</td><td class="n">0</td><td></td></tr>')
        continue
    g = GLYPHS[ch]
    exs = []
    for e in EX.get(ch, [])[:7]:
        x0, y0, x1, y1 = e['box']
        pad = 3
        yc = BOX[e['line']]['yc']
        bb = [x0 - pad, yc - 38, x1 + pad, yc + 22]
        exs.append(sprite(bb, 1.15, 'spr ex', f"line {e['line']}, “{e['word']}”" + (' (drawn with the I sign)' if e.get('sign') != ch else ' (damaged)' if e['flag'] else ''),
                          f'data-line="{e["line"]}" data-x="{(x0 + x1) // 2}"'))
    key_rows.append(f'<tr><td class="L">{ch}</td><td class="gl">{glyph_svg(ch, 34)}<div class="u">{esc(g["u"])}</div></td>'
                    f'<td>{esc(g["desc"])}</td><td class="n">{cnt.get(ch, 0)}</td><td class="exs">{"".join(exs)}</td></tr>')

inter_rows = []
for L in DATA:
    lid = L['id']; yc = L['yc']
    xs = [w['box'][0] if w['clear'] else min(g['box'][0] for g in w['glyphs']) for w in L['words']]
    xe = [w['box'][2] if w['clear'] else max(g['box'][2] for g in w['glyphs']) for w in L['words']]
    strip = sprite([min(xs) - 8, yc - 42, max(xe) + 8, yc + 24], 0.82, 'spr strip', f'scan, line {lid}', f'data-line="{lid}"')
    gw = []
    for w in L['words']:
        if w['clear']:
            gw.append(f'<span class="cw">{esc(w["text"])}</span>')
        else:
            cells = ''.join(f'<span class="gc{" fl" if g["flag"] else ""}">{glyph_svg(g["sign"], 24) if g["ch"] != "." else "<b class=dot>.</b>"}<i>{g["ch"]}</i></span>' for g in w['glyphs'])
            gw.append(f'<span class="gw">{cells}</span>')
    note = NOTES.get(lid, '')
    inter_rows.append(
        f'<div class="row" id="L{lid}"><div class="lab">{lid}</div><div class="mid">{strip}<div class="glw">{"".join(gw)}</div></div>'
        f'<div class="rd"><div class="reading">{esc(READING[lid])}</div>{f"<div class=small>{note}</div>" if note else ""}</div></div>')

# changes vs. u/8cht
CHANGES = [
    ('Salutation', '“Ms. or Msg”', '<b>Miss</b> (clear cursive, looped double s)'),
    ('1.01', '“Faith pr Joe”', 'Same letters, F A I T H &nbsp;P R &nbsp;I O E: the “J” is drawn as the I sign'),
    ('1.02', '“i(s)”', 'I faint, S lost in the vertical fold'),
    ('1.05', '“g(o)ing”', 'Written <b>GING</b>: no O sign was ever there'),
    ('1.12', '“before-hand?(=unreadable)”', '<b>BETTER</b> (six signs B E T T E R): “tell him any better”'),
    ('1.15', '“he see”', 'Confirmed: three signs S E E'),
    ('2.01', '“o,h. line”', '<b>OH. LINE</b>: O, H, full stop, L I N E'),
    ('2.02', '“darlling (yes 2xL)”', 'Confirmed: two L signs'),
    ('2.04', '“might be belthan june, ..ybf.. or the stile”', 'Smeared along the horizontal fold; only a V sign and an E sign survive. Unread'),
    ('Header', '“Beltan … June”', 'Clear cursive <b>Belland(?) / June the 16 92</b>; place name uncertain'),
    ('Page 2 foot', '“play around with night and good by”', 'A second hand using a vowel-to-digit code: <b>n3ght</b> = night, <b>f4r</b> = for, <b>y45</b> = you (a1 e2 i3 o4 u5)'),
]
change_rows = ''.join(f'<tr><td class="mono">{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in CHANGES)

# letter-frequency mini table
freq_cells = ''.join(f'<span class="fq"><b>{ch}</b>{n}</span>' for ch, n in sorted(cnt.items(), key=lambda kv: -kv[1]))

full_reading = ' '.join(READING[k] for k in READING if k.startswith('1.'))

JS_DATA = json.dumps(dict(lines=DATA, glyphs={k: dict(p=v['p'], d=v.get('d', []), u=v['u']) for k, v in GLYPHS.items()},
                          smudged=list(SMUDGED), second=SECOND_HAND, cursive=CURSIVE_TOP), separators=(',', ':'))

second_sprite = sprite([1285, 515, 1890, 765], 0.95, 'spr wide', 'page 2, lower half')
smudge_sprite = sprite([1235, 455, 1830, 530], 0.95, 'spr wide', 'page 2, smeared line')
header_sprite = sprite([370, 220, 1080, 410], 0.9, 'spr wide', 'page 1 heading')

HTML = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>“From a genealogy group”: the Faith letter in a homemade sign alphabet, solved</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
  --accent:#2f6b55;--blue:#2a6f97;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;--bad:#b42318;--bad-soft:#fde4e1;
  --hl:#fff1b8;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace;--glyph:#3b2f2a}}
@media (prefers-color-scheme:dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;
  --soft:#22272c;--accent:#7cc4a6;--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018;--bad:#f0857a;--bad-soft:#3a1f1c;
  --hl:#4a3f12;--glyph:#e9dccd}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header,main{{max-width:1180px;margin:0 auto;padding:0 22px}}
header{{padding-top:28px}}
h1{{font-size:27px;margin:0 0 4px;letter-spacing:-.01em}}
h2{{font-size:21px;margin:0 0 8px}} h3{{font-size:16px;margin:18px 0 6px}}
section{{margin-top:40px}}
a{{color:var(--blue)}}
.sub{{color:var(--muted);font-size:14px}}
nav.toc{{margin-top:14px;font-size:13.5px;color:var(--muted)}} nav.toc a{{margin-right:10px}}
.status{{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}}
.muted{{color:var(--muted)}} .small{{font-size:13px}} .mono{{font-family:var(--mono)}}
code{{font-family:var(--mono);background:var(--soft);padding:1px 5px;border-radius:4px;font-size:13px}}
pre{{font-family:var(--mono);font-size:13px;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 14px;overflow:auto;line-height:1.45;white-space:pre-wrap}}
.note{{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px;margin:12px 0}}
.ok{{background:var(--good-soft);border-left:4px solid var(--good);padding:8px 12px;border-radius:4px;font-size:14px;margin:12px 0}}
table.t{{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);font-size:14px}}
table.t th,table.t td{{padding:5px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}}
table.t th{{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}}
td.n{{text-align:right;font-family:var(--mono)}} td.L{{font:700 18px var(--mono);width:34px;text-align:center}}
tr.unseen td{{color:var(--muted)}}
.prose{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:16px 20px;line-height:1.75;font-size:16.5px;font-family:Georgia,"Times New Roman",serif}}
.prose .sic{{color:var(--muted);font-size:13px;font-family:inherit}}
button{{font:inherit;font-size:13px;padding:4px 10px;border-radius:6px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}}
button.on{{border-color:var(--accent);background:var(--good-soft)}}
textarea,input[type=text]{{width:100%;font:14px var(--mono);background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:8px}}
textarea{{min-height:70px}}
svg.g{{stroke:var(--glyph);stroke-width:2.3;stroke-linecap:round;stroke-linejoin:round;fill:none;vertical-align:middle}}
svg.g circle{{fill:var(--glyph);stroke:none}}
.gx{{display:inline-block;border:1px dashed var(--muted);border-radius:3px;padding:0 3px;font:12px var(--mono);color:var(--muted);vertical-align:middle}}
/* sprites cut from the enhanced scan */
.spr{{display:inline-block;background-image:url(img/scan_enhanced.jpg);background-repeat:no-repeat;border-radius:3px;vertical-align:middle}}
.spr.ex{{margin:2px 3px;border:1px solid var(--line);cursor:pointer}}
.spr.ex:hover{{outline:2px solid #d4a017}}
.spr.strip{{display:block;max-width:100%;border:1px solid var(--line);cursor:pointer}}
.spr.wide{{display:block;max-width:100%;border:1px solid var(--line)}}
td.gl{{text-align:center;width:70px}} td.gl .u{{font:12px var(--mono);color:var(--muted)}}
td.exs{{line-height:0}}
/* viewer */
#viewer{{position:relative;border:1px solid var(--line);border-radius:8px;overflow:auto;max-height:82vh;background:#ddd}}
#viewer .inner{{position:relative;width:100%}}
#viewer img{{display:block;width:100%}}
#viewer svg.ov{{position:absolute;left:0;top:0;width:100%;height:100%}}
.gb{{fill:transparent;stroke:rgba(42,111,151,.55);stroke-width:1.6;cursor:pointer}}
.gb.fl{{stroke:rgba(180,35,24,.7);stroke-dasharray:4 3}}
.gb:hover,.gb.hl{{fill:rgba(255,210,0,.30);stroke:#d4a017;stroke-width:2.5}}
.hideboxes .gb{{stroke:transparent}} .hideboxes .gb.hl{{stroke:#d4a017}}
.lt{{font:700 21px var(--mono);fill:#b42318;paint-order:stroke;stroke:#fffbea;stroke-width:5px;stroke-opacity:.9;pointer-events:none;text-anchor:middle}}
.wt{{font:italic 700 26px Georgia,serif;fill:#1d5f9e;paint-order:stroke;stroke:#fffbea;stroke-width:6px;stroke-opacity:.9;pointer-events:none;text-anchor:middle}}
.ctrl{{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0;align-items:center}}
#vinfo{{font-size:14px;min-height:2.6em;margin:6px 0}}
/* interlinear */
.inter{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:6px 10px}}
.row{{display:grid;grid-template-columns:42px minmax(0,1fr) 250px;gap:12px;padding:10px 0;border-bottom:1px solid var(--line);align-items:center}}
.row:last-child{{border-bottom:0}} .row.hl{{background:var(--hl)}}
@media (max-width:900px){{.row{{grid-template-columns:36px minmax(0,1fr)}} .row .rd{{grid-column:2}}}}
.lab{{font:12px var(--mono);color:var(--muted)}}
.glw{{margin-top:6px;display:flex;flex-wrap:wrap;gap:4px 16px;align-items:flex-end}}
.gw{{display:inline-flex;gap:1px}}
.gc{{display:inline-flex;flex-direction:column;align-items:center;min-width:19px}}
.gc i{{font:700 12px var(--mono);font-style:normal;color:var(--accent)}}
.gc.fl i{{color:var(--bad)}}
.gc .dot{{font-size:20px;line-height:24px}}
.cw{{font:italic 15px Georgia,serif;color:var(--muted)}}
.reading{{font:16px Georgia,serif}}
.fq{{display:inline-block;font:12.5px var(--mono);border:1px solid var(--line);border-radius:4px;padding:1px 5px;margin:2px;background:var(--panel)}}
.fq b{{color:var(--accent);margin-right:4px}}
/* encoder / decoder */
.encout{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px;min-height:56px;display:flex;flex-wrap:wrap;gap:4px 14px;align-items:flex-end}}
.kb{{display:flex;flex-wrap:wrap;gap:4px;margin:8px 0}}
.kb button{{padding:2px 4px;min-width:34px}} .kb button i{{display:block;font:10px var(--mono);font-style:normal;color:var(--muted)}}
.twocol{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:22px;align-items:start}}
@media (max-width:900px){{.twocol{{grid-template-columns:1fr}}}}
</style>
</head>
<body>
<header>
<h1>“From a genealogy group”: the Faith letter in a homemade sign alphabet</h1>
<div class="sub">A two-page pencil note with a clear cursive heading “Belland(?) June the 16 92 / Miss …” and a body written in invented signs.
Posted to the Facebook group <a href="https://www.facebook.com/groups/LemkoAncestryandDNA/posts/650923498440098">Lemko Ancestry &amp; DNA</a> by a member whose cousin found it among his late father’s things; the family thought it might be Ukrainian or Rusyn.
Cross-posted to <a href="https://www.reddit.com/r/codes/comments/6nneoc/from_a_genealogy_group_known_language_or_a/">r/codes</a> by u/doranchak on 16 July 2017
(<a href="https://i.imgur.com/8rvLDxz.jpg">scan</a>). u/8cht broke it the next day and posted a partial reading.</div>
<div class="status">SOLVED: simple substitution, English. Every sign is read below; only one smeared line on page 2 stays unread</div>
<nav class="toc"><a href="#reading">Reading</a><a href="#viewer-sec">Scan viewer</a><a href="#key">Key</a><a href="#lines">Line by line</a><a href="#changes">What changed</a><a href="#method">How it was read</a><a href="#context">Date and context</a><a href="#second">Page 2 second hand</a><a href="#tools">Encoder / decoder</a><a href="#files">Files</a></nav>
</header>
<main>

<section id="reading">
<h2>The letter</h2>
<div class="prose">
<p><i>Belland(?), June the 16 [18]92.</i></p>
<p>Miss Faith, pr. Joe.<br>
As there is no supper this week, but there will be next week, Bid is going<span class="sic"> [written “ging”]</span> to have one.
I have got Jim on his ear. I told him that John was to see you last week and was up Monday night.
You must not tell him any better, for he will ask you about it the first time he see<span class="sic">[s]</span> you. That is all.
Don’t let Lamia see this.</p>
<p><i>(page 2)</i> Oh. Line &nbsp;— good by, darlling<span class="sic"> [sic]</span>, x kiss for you.
<span class="sic">[one smeared line, unread]</span></p>
</div>
<p class="small muted">In plain words: there is no (church or club) supper this week, there will be next week, and Bid will host one. The writer has
teased Jim into a temper (“on his ear”, period slang for angry) by telling him that John came calling on Faith last week and again on Monday night,
and asks Faith not to put Jim right when he quizzes her. “Bid” is the old pet form of Bridget.</p>
<div class="ok">{NSIGNS} enciphered letters, {len(cnt)} different signs, one sign per letter and no letter with two signs, except that the J of “Joe” is written with the I sign.
C, Q and Z never occur. Words are spaced, and full stops are written as plain dots.</div>
</section>

<section id="viewer-sec">
<h2>Scan viewer</h2>
<p class="small muted">Contrast-flattened scan with every sign boxed. Hover a box to see its letter; click to highlight every sign for the same letter.
Red dashed boxes are signs damaged by the folds.</p>
<div class="ctrl">
<button id="bBox" class="on">Boxes</button><button id="bLet">Letters</button><button id="bWord">Words</button>
<button id="bOrig">Original scan</button>
<span class="small muted">Zoom</span><button data-z="100" class="zb on">100%</button><button data-z="160" class="zb">160%</button><button data-z="240" class="zb">240%</button>
<button id="bClear">Clear highlight</button>
</div>
<div id="vinfo" class="muted">Hover a sign.</div>
<div id="viewer"><div class="inner"><img id="scan" src="img/scan_enhanced.jpg" alt="Two-page pencil letter: cursive heading Belland June the 16 92, then lines of invented signs; page 2 has more signs and child-like cursive with digits"><svg class="ov" id="ov" viewBox="0 0 {IMG_W} {IMG_H}"></svg></div></div>
</section>

<section id="key">
<h2>The key</h2>
<p class="small muted">The drawn form is a tidy rendering of the sign; the crops are the writer’s own examples (click one to find it on the scan).
Counts are for the enciphered text only.</p>
<table class="t">
<tr><th>Letter</th><th>Sign</th><th>What it looks like</th><th>Count</th><th>Examples from the letter</th></tr>
{''.join(key_rows)}
</table>
<p class="small">Letter counts: {freq_cells}</p>
<p class="small muted">Several signs look like the Roman letter disguised: T turned upside down, U drawn as an inverted ∩ (π), D, B and P reduced to an upright plus dots,
H with its sides bowed into )(, small n and m with a cap over them, E and F left almost as they are. It looks like a private alphabet made up by the two correspondents
rather than a published one.</p>
</section>

<section id="lines">
<h2>Line by line</h2>
<p class="small muted">Each line: the scan strip, the signs in drawn form with their letters (red = damaged), and the reading.</p>
<div class="inter">
{''.join(inter_rows)}
<div class="row"><div class="lab">2.04</div><div class="mid">{smudge_sprite}</div><div class="rd"><div class="reading muted">[unread]</div><div class="small">Rubbed and smeared along the horizontal fold. A V sign (2·) near x≈1705 and an E sign near x≈1785 can be made out, nothing more. u/8cht’s guesses (“belthan june”, “the stile”) cannot be checked against it.</div></div></div>
</div>
</section>

<section id="changes">
<h2>What changed from the 2017 partial solution</h2>
<p class="small muted">u/8cht’s reading (posted behind spoiler tags on 17 July 2017) was right in nearly every word. This page re-reads every sign and settles the gaps.</p>
<table class="t"><tr><th>Where</th><th>u/8cht, 2017</th><th>Now</th></tr>{change_rows}</table>
</section>

<section id="method">
<h2>How it was read</h2>
<ol>
<li><b>Transcription.</b> The 2048×1488 scan was background-flattened (divided by a heavily blurred, dilated copy of itself) to lift the pencil out of the grey paper and fold shadows.
Each sign was then boxed by hand line by line and the box tightened to the ink inside it (<code>work/transcription.py</code>, <code>work/boxes.py</code>); 280 boxes in all.</li>
<li><b>Key.</b> With u/8cht’s reading as a crib, every box was given its letter and the boxes were grouped into one gallery per letter
(<code>work/gallery.py</code>). Each gallery shows a single consistent shape, and no shape turns up in two galleries. That is the check that the substitution is a plain one-sign-per-letter alphabet.</li>
<li><b>Damaged spots.</b> The fold-damaged word on line 1.12 has six signs: E, T, E and R are clear, the B is blurred and the first T sits in the crease:
<b>BETTER</b>, which also gives the idiom “tell him any better”. Line 1.05 has no room for an O in “going”, and line 1.15 has only three signs for “sees”.</li>
<li><b>No frequency attack was needed:</b> the crib already fits all 23 sign types. Without it, the short words (I, IS, IT, THE, THAT, YOU) and the doubled letters
in SUPPER, WEEK, SEE, TELL, ALL and BETTER would break a 274-letter monoalphabetic text quickly, which is how u/8cht described doing it.</li>
</ol>
</section>

<section id="context">
<h2>Date and context</h2>
<figure>{header_sprite}<figcaption>Clear cursive heading: “Belland(?) / June the 16 92 / Miss”. The place name may also be “Beltand” or similar.</figcaption></figure>
<p>The family took “92” to mean 1992. The letter itself points to <b>1892</b>:</p>
<ul>
<li>the heading is Victorian copperplate (“June the 16”), and “Miss” is written with the old looped double s;</li>
<li>the wording: “Miss Faith, pr. [per] Joe” for a note sent by hand, “good by”, “I have got Jim on his ear” (period US slang for making someone angry),
“tell him any better”, a week-night supper, a friend called “Bid” (Bridget);</li>
<li>the cousin himself doubted it was his daughter’s (she was born in 1978), and the original is said to be very faded.</li>
</ul>
<p>So this is most likely a note to a young woman called Faith, written in an English-speaking town in 1892, with nothing to do with Ukrainian or Rusyn. How it reached the family is unknown.
The paper carries a printed stationer’s mark, “FOUNTAIN”, at the head of each leaf (it shows through, reversed, on page 1).</p>
</section>

<section id="second">
<h2>Page 2: a second hand</h2>
<figure>{second_sprite}<figcaption>Lower page 2: “good by”, then “n5n43d 01T5-3217.”, “n3ght good f4r”, “y45 muu6 m4!” in a looser, child-like cursive.</figcaption></figure>
<p>Under the signed-off note someone else wrote in ordinary cursive, swapping vowels for digits: <b>a=1, e=2, i=3, o=4, u=5</b>.
<code>n3ght</code> = night, <code>f4r</code> = for, <code>y45</code> = you (the 5 looks like an s). “good” is left in clear.
The first line (<code>n5n43d 01T5-3217.</code>) and the end of the last (<code>muu6 m4!</code>) do not come out under that rule and stay unread.
They may be practice or play, perhaps by a younger child who saw the note.
A faint “good by” also stands in clear at the top of page 2, above the signs.</p>
</section>

<section id="tools">
<h2>Encoder / decoder</h2>
<div class="twocol">
<div>
<h3>Encode</h3>
<textarea id="encIn">Dont let Lamia see this.</textarea>
<div class="encout" id="encOut"></div>
<p class="small muted">C, Q and Z have no sign in the letter; they are shown as dashed plain letters.</p>
</div>
<div>
<h3>Decode (click the signs you see)</h3>
<div class="kb" id="kb"></div>
<div class="ctrl"><button id="kbSp">space</button><button id="kbDot">.</button><button id="kbBk">⌫</button><button id="kbClr">clear</button></div>
<div class="encout" id="decSigns"></div>
<input type="text" id="decOut" readonly>
</div>
</div>
</section>

<section id="files">
<h2>Files</h2>
<ul class="small">
<li><code>data/8rvLDxz.jpg</code>: the scan as posted (imgur, 2048×1488)</li>
<li><code>img/scan_enhanced.jpg</code>: background-flattened scan used for the viewer and crops</li>
<li><code>results/plaintext.txt</code>, <code>results/key.txt</code>, <code>results/transcription.txt</code> (Unicode look-alikes), <code>results/glyph_boxes.json</code> (every sign with its box)</li>
<li><code>work/transcription.py</code> (hand transcription with x-ranges), <code>work/boxes.py</code> (tightens boxes to the ink), <code>work/gallery.py</code> and <code>work/overlay2.py</code> (per-letter galleries and box overlays for checking), <code>work/build_report.py</code> (this page)</li>
</ul>
</section>
<p class="small muted" style="margin:40px 0">Sources: Facebook group Lemko Ancestry &amp; DNA (post 650923498440098); r/codes thread 6nneoc (u/doranchak, 16 July 2017; solution comments by u/8cht, 17 July 2017).</p>
</main>
<script>
const D={JS_DATA};
const NS='http://www.w3.org/2000/svg';
function gsvg(ch,size){{const g=D.glyphs[ch];if(!g){{const s=document.createElement('span');s.className='gx';s.textContent=ch;return s;}}
 const s=document.createElementNS(NS,'svg');s.setAttribute('class','g');s.setAttribute('viewBox','0 0 24 32');s.setAttribute('width',size*0.75);s.setAttribute('height',size);
 const p=document.createElementNS(NS,'path');p.setAttribute('d',g.p);s.appendChild(p);
 for(const [x,y] of g.d){{const c=document.createElementNS(NS,'circle');c.setAttribute('cx',x);c.setAttribute('cy',y);c.setAttribute('r',1.7);s.appendChild(c);}}
 return s;}}
// ---------- viewer
const ov=document.getElementById('ov'), info=document.getElementById('vinfo');
const boxes=[];
for(const L of D.lines){{for(const w of L.words){{
  if(w.clear) continue;
  const xs=w.glyphs.map(g=>g.box[0]), xe=w.glyphs.map(g=>g.box[2]), yb=Math.max(...w.glyphs.map(g=>g.box[3]));
  const wt=document.createElementNS(NS,'text');wt.setAttribute('class','wt');wt.setAttribute('x',(Math.min(...xs)+Math.max(...xe))/2);wt.setAttribute('y',L.yc+44);wt.textContent=w.text;wt.style.display='none';ov.appendChild(wt);
  for(const g of w.glyphs){{
    const [x0,y0,x1,y1]=g.box;
    const r=document.createElementNS(NS,'rect');r.setAttribute('x',x0);r.setAttribute('y',y0);r.setAttribute('width',x1-x0);r.setAttribute('height',y1-y0);r.setAttribute('rx',3);
    r.setAttribute('class','gb'+(g.flag?' fl':''));r.dataset.ch=g.ch;
    r.addEventListener('mouseenter',()=>{{info.innerHTML='Line <b>'+L.id+'</b>, word <b>'+w.text+'</b>: sign = <b>'+g.ch+'</b>'+(g.flag==='f'?' (in the fold)':g.flag==='?'?' (damaged / doubtful)':g.flag==='x'?' (writer’s slip)':'');}});
    r.addEventListener('click',()=>hl(g.ch));
    ov.appendChild(r);boxes.push(r);
    const t=document.createElementNS(NS,'text');t.setAttribute('class','lt');t.setAttribute('x',(x0+x1)/2);t.setAttribute('y',L.yc+40);t.textContent=g.ch;t.style.display='none';ov.appendChild(t);
  }}
}}}}
function hl(ch){{for(const r of boxes) r.classList.toggle('hl',r.dataset.ch===ch);
  const n=boxes.filter(r=>r.dataset.ch===ch).length;info.innerHTML='Highlighted all <b>'+n+'</b> signs for <b>'+ch+'</b>.';}}
function tog(id,fn){{const b=document.getElementById(id);b.addEventListener('click',()=>{{b.classList.toggle('on');fn(b.classList.contains('on'));}});}}
tog('bBox',on=>document.getElementById('viewer').classList.toggle('hideboxes',!on));
tog('bLet',on=>ov.querySelectorAll('.lt').forEach(t=>t.style.display=on?'':'none'));
tog('bWord',on=>ov.querySelectorAll('.wt').forEach(t=>t.style.display=on?'':'none'));
tog('bOrig',on=>document.getElementById('scan').src=on?'data/8rvLDxz.jpg':'img/scan_enhanced.jpg');
document.getElementById('bClear').onclick=()=>{{boxes.forEach(r=>r.classList.remove('hl'));info.textContent='Hover a sign.';}};
document.querySelectorAll('.zb').forEach(b=>b.onclick=()=>{{document.querySelectorAll('.zb').forEach(x=>x.classList.remove('on'));b.classList.add('on');
  document.querySelector('#viewer .inner').style.width=b.dataset.z+'%';}});
function goto(line,x){{const L=D.lines.find(l=>l.id===line);if(!L)return;const v=document.getElementById('viewer');
  document.getElementById('viewer-sec').scrollIntoView({{behavior:'smooth'}});
  const inner=v.querySelector('.inner');const sc=inner.clientWidth/{IMG_W};
  v.scrollTo({{left:x*sc-v.clientWidth/2,top:L.yc*sc-v.clientHeight/2,behavior:'smooth'}});
  for(const r of boxes){{const bx=+r.getAttribute('x'),bw=+r.getAttribute('width'),by=+r.getAttribute('y');r.classList.toggle('hl',x>=bx&&x<=bx+bw&&Math.abs(by-L.yc)<60);}}}}
document.querySelectorAll('.spr.ex').forEach(e=>e.addEventListener('click',()=>goto(e.dataset.line,+e.dataset.x)));
document.querySelectorAll('.spr.strip').forEach(e=>e.addEventListener('click',ev=>{{const L=D.lines.find(l=>l.id===e.dataset.line);
  const all=L.words.flatMap(w=>w.clear?[w.box]:w.glyphs.map(g=>g.box));const x0=Math.min(...all.map(b=>b[0]))-8;const rect=e.getBoundingClientRect();
  goto(L.id,x0+(ev.clientX-rect.left)/rect.width*(Math.max(...all.map(b=>b[2]))+8-x0));}}));
// ---------- encoder
const encIn=document.getElementById('encIn'),encOut=document.getElementById('encOut');
function enc(){{encOut.innerHTML='';for(const word of encIn.value.toUpperCase().split(/\\s+/).filter(Boolean)){{
  const w=document.createElement('span');w.className='gw';
  for(const ch of word){{if(/[A-Z]/.test(ch)){{const c=document.createElement('span');c.className='gc';c.appendChild(gsvg(ch,30));const i=document.createElement('i');i.textContent=ch;c.appendChild(i);w.appendChild(c);}}
    else if(ch==='.'){{const c=document.createElement('span');c.className='gc';c.innerHTML='<b class=dot>.</b><i>&nbsp;</i>';w.appendChild(c);}}}}
  encOut.appendChild(w);}}}}
encIn.addEventListener('input',enc);enc();
// ---------- decoder keyboard
const kb=document.getElementById('kb'),decS=document.getElementById('decSigns'),decO=document.getElementById('decOut');let seq=[];
for(const ch of Object.keys(D.glyphs).sort()){{const b=document.createElement('button');b.appendChild(gsvg(ch,26));const i=document.createElement('i');i.textContent=ch;b.appendChild(i);
  b.title='sign for '+ch;b.onclick=()=>{{seq.push(ch);dec();}};kb.appendChild(b);}}
function dec(){{decS.innerHTML='';let w=document.createElement('span');w.className='gw';
  for(const ch of seq){{if(ch===' '){{decS.appendChild(w);w=document.createElement('span');w.className='gw';continue;}}
    const c=document.createElement('span');c.className='gc';if(ch==='.')c.innerHTML='<b class=dot>.</b>';else c.appendChild(gsvg(ch,30));w.appendChild(c);}}
  decS.appendChild(w);decO.value=seq.join('');}}
document.getElementById('kbSp').onclick=()=>{{seq.push(' ');dec();}};
document.getElementById('kbDot').onclick=()=>{{seq.push('.');dec();}};
document.getElementById('kbBk').onclick=()=>{{seq.pop();dec();}};
document.getElementById('kbClr').onclick=()=>{{seq=[];dec();}};
dec();
</script>
</body>
</html>
'''
open(ROOT + '/index.html', 'w').write(HTML)
print('index.html', len(HTML), 'bytes;', NSIGNS, 'signs;', len(cnt), 'types;', dict(cnt))
