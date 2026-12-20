"""Build ../index.html for the jkaamaine six-glyph pair cipher (r/codes i6ky8u)."""
import json, os, sys, html, datetime
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from common import LINES, GLYPHS
from solution import KEY, SPACE_NAMES, pairs, reading_order, decode

R = lambda *p: os.path.join(here, '..', *p)
post = json.load(open(R('src', 'post_as.json')))['data'][0]
comments = json.load(open(R('src', 'comments_as.json')))['data']
boxes = json.load(open(R('results', 'pair_boxes.json')))
variants = [l.rstrip('\n').split('\t') for l in open(R('results', 'variant_scores.tsv'))]
keyj = json.load(open(R('results', 'key.json')))

def esc(s): return html.escape(s, quote=True)
def utc(t): return datetime.datetime.fromtimestamp(int(t), datetime.UTC).strftime('%Y-%m-%d %H:%M UTC')

# ---------- glyph SVG ----------
GPATH = {'s': 'M7 17 L7 30', 'I': 'M7 2 L7 30', 'L': 'M3 2 L3 30 L13 30', 'J': 'M11 2 L11 30 L1 30',
         'G': 'M3 30 L3 2 L13 2', 'T': 'M11 30 L11 2 L1 2'}
GNAME = {'s': 'short bar', 'I': 'long bar', 'L': 'L', 'J': 'mirrored L', 'G': 'Γ (gamma)', 'T': 'mirrored Γ'}
def gsvg(p, h=30):
    w = 15 * len(p) + 2
    paths = ''.join(f'<path transform="translate({1 + 15 * i},0)" d="{GPATH[c]}"/>' for i, c in enumerate(p))
    return f'<svg class="gl" viewBox="0 0 {w} 32" width="{w * h // 32}" height="{h}">{paths}</svg>'

# ---------- plaintext ----------
pt_raw = decode()
pt_clean = 'IF YO[U] REALLY WANT TO KNOW THE TRUT[H] I DONT REMEMBER THE REST OF IT. WHAT A SHAME.'

# ---------- key grid ----------
def cell(p):
    v = KEY.get(p)
    if v is None:
        return f'<td class="kc unk">{gsvg(p, 24)}<div class="kv">?</div></td>'
    lab = {' cc': 'space C_C', ' vc': 'space V_C', ' cv': 'space C_V', '.': 'full stop'}.get(v, v)
    cls = 'sp' if v.startswith(' ') else ('pu' if v == '.' else 'le')
    return f'<td class="kc {cls}">{gsvg(p, 24)}<div class="kv">{esc(lab)}</div></td>'
grid = '<table class="kg"><tr><th>1st \\ 2nd</th>' + ''.join(f'<th>{gsvg(c, 22)}<br><span class="small">{GNAME[c]}</span></th>' for c in GLYPHS) + '</tr>'
for a in GLYPHS:
    grid += f'<tr><th>{gsvg(a, 22)}<br><span class="small">{GNAME[a]}</span></th>' + ''.join(cell(a + b) for b in GLYPHS) + '</tr>'
grid += '</table>'

from collections import Counter
cnt = Counter(p for _, _, p in reading_order())
letter_rows = ''
for p, v in sorted(KEY.items(), key=lambda kv: (kv[1].startswith(' ') or kv[1] == '.', kv[1])):
    lab = SPACE_NAMES.get(v, 'full stop' if v == '.' else v)
    letter_rows += f'<tr><td class="big">{esc(v if len(v) == 1 else "␣")}</td><td>{esc(lab)}</td><td>{gsvg(p, 26)}</td><td class="mono">{p}</td><td class="num">{cnt[p]}</td></tr>'
missing_letters = ' '.join(keyj['letters_not_in_text'])
unused = keyj['unused_pairs']
unused_svgs = ' '.join(f'<span class="uchip">{gsvg(p, 22)}<span class="mono">{p}</span></span>' for p in unused)
key_lines = '\n'.join(f'{(v if len(v) == 1 else "_" + v.strip().upper())}: {p}' for p, v in sorted(KEY.items(), key=lambda kv: kv[1]))

# ---------- space check ----------
VOW = set('AEIOUY')
seq = reading_order()
txt = [KEY[p] for _, _, p in seq]
sp_rows = ''
for i, (li, k, p) in enumerate(seq):
    v = KEY[p]
    if not v.startswith(' '):
        continue
    a = txt[i - 1] if i > 0 else ''
    b = txt[i + 1] if i + 1 < len(txt) else ''
    ctx = ('V' if a in VOW else 'C') + '_' + ('V' if b in VOW - {'Y'} else 'C')   # Y: vowel at a word's end, consonant at its start
    # word before / after
    j = i - 1; wb = ''
    while j >= 0 and not txt[j].startswith(' ') and txt[j] != '.': wb = txt[j] + wb; j -= 1
    j = i + 1; wa = ''
    while j < len(txt) and not txt[j].startswith(' ') and txt[j] != '.': wa += txt[j]; j += 1
    ok = {' cc': 'C_C', ' vc': 'V_C', ' cv': 'C_V'}[v] == ctx
    sp_rows += f'<tr><td>{li + 1}</td><td>{gsvg(p, 22)} <span class="mono">{p}</span></td><td class="mono">{esc(wb)} ␣ {esc(wa)}</td><td class="mono">{a}_{b}</td><td>{ctx}</td><td>{"✔" if ok else "✘"}</td></tr>'

# ---------- variant table ----------
VDESC = {'id': 'as written', 'rev': 'reversed glyph by glyph', 'swap': 'glyphs swapped inside each pair',
         'revpairs': 'pairs read right to left', 'mir': 'mirror-written', 'mironly': 'glyphs mirrored',
         'flip': 'glyphs flipped upside down', 'rot': 'rotated 180°'}
vrows = ''
seen = set()
shown = 0
for sc, pen, name in variants:
    parts = name.split('-')
    rank = variants.index([sc, pen, name]) + 1
    if shown >= 10 or name == 'id-id-id-id-id':
        continue
    shown += 1
    vrows += f'<tr{" class=hl" if name == "id-revpairs-id-revpairs-id" else ""}><td class="num">{rank}</td><td class="mono">{esc(name)}</td><td class="num">{int(sc):,}</td><td class="num">{pen.split("=")[1]}</td></tr>'
id_rank = [i for i, v in enumerate(variants) if v[2] == 'id-id-id-id-id'][0] + 1
idv = [v for v in variants if v[2] == 'id-id-id-id-id'][0]
vrows += f'<tr><td class="num">{id_rank}</td><td class="mono">id-id-id-id-id (every line left to right)</td><td class="num">{int(idv[0]):,}</td><td class="num">{idv[1].split("=")[1]}</td></tr>'

# ---------- transcription chips ----------
def line_chips():
    out = ''
    for li, line in enumerate(LINES):
        ps = pairs(line)
        chips = ''.join(f'<span class="chip">{gsvg(p, 26)}<span class="tk">{p}</span></span>' for p in ps)
        out += f'<div class="line"><span class="ln">{li + 1} {"→" if li % 2 == 0 else "←"}</span>{chips}</div>'
    return out
def reading_chips():
    out = ''
    for li, line in enumerate(LINES):
        ps = pairs(line)
        if li % 2 == 1: ps = ps[::-1]
        chips = ''
        for p in ps:
            v = KEY[p]
            lab = '␣' if v.startswith(' ') else v
            chips += f'<span class="chip">{gsvg(p, 26)}<span class="en">{esc(lab)}</span></span>'
        out += f'<div class="line"><span class="ln">{li + 1}</span>{chips}</div>'
    return out

# ---------- comments (thread) ----------
cm_rows = ''
for c in sorted(comments, key=lambda c: c['created_utc']):
    if c['author'] == 'AutoModerator':
        continue
    body = c['body']
    body = body.replace('>!', '').replace('!<', '')
    if len(body) > 330:
        body = body[:330] + '…'
    who = 'u/' + c['author'] if c['author'] != '[deleted]' else '[deleted account]'
    cm_rows += f'<tr><td class="small">{utc(c["created_utc"])[:16]}</td><td>{esc(who)}</td><td>{esc(body)}</td></tr>'

data_js = json.dumps(dict(key=KEY, boxes=boxes, gpath=GPATH, lines=LINES))

tpl = open(os.path.join(here, 'template.html')).read()
out = (tpl.replace('{{PT_RAW}}', esc(pt_raw)).replace('{{PT_CLEAN}}', esc(pt_clean))
       .replace('{{GRID}}', grid).replace('{{LETTER_ROWS}}', letter_rows).replace('{{MISSING}}', missing_letters)
       .replace('{{UNUSED}}', unused_svgs).replace('{{NUNUSED}}', str(len(unused))).replace('{{KEYLINES}}', esc(key_lines))
       .replace('{{SPROWS}}', sp_rows).replace('{{VROWS}}', vrows).replace('{{NVAR}}', str(len(variants)))
       .replace('{{LINECHIPS}}', line_chips()).replace('{{READCHIPS}}', reading_chips())
       .replace('{{COMMENTS}}', cm_rows).replace('{{POSTDATE}}', utc(post['created_utc']))
       .replace('{{DATA}}', data_js)
       .replace('{{GS}}', ''.join(f'<span class="uchip">{gsvg(c, 26)}<span class="mono">{c}</span> {GNAME[c]}</span>' for c in GLYPHS)))
assert '{{' not in out, out[out.index('{{'):out.index('{{') + 40]
open(R('index.html'), 'w').write(out)
print('wrote', R('index.html'), len(out))
