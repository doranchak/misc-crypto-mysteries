#!/usr/bin/env python3
"""Build index.html for the Triangular Book of St. Germain (MS 209) from template.html, data/ and glyphs/.

    python3 build_report.py
"""
import html, json, os, re, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
from parse_tr import parse, letters  # noqa: E402

D = lambda *p: os.path.join(HERE, *p)
esc = html.escape

pages = parse(D('data', 'transcription.txt'))
PG = {p['page']: p for p in pages}

def read_paged(path):
    out, cur = {}, None
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if line.startswith('#') or not line.strip():
            continue
        m = re.match(r'=== (p\d\d)', line)
        if m:
            cur = m.group(1); out[cur] = ''; continue
        out[cur] += (' ' if out[cur] else '') + line.strip()
    return out

FR = read_paged(D('data', 'french.txt'))
EN = read_paged(D('data', 'english.txt'))

NAMES_RE = re.compile(r'\b([A-ZÀ-ÝᎯ]{2,}(?:-[A-ZᎯ]+)?)\b')
def fr_html(t):
    # tokenise editorial marks first, escape the rest
    out, i = [], 0
    pat = re.compile(r'\[([^\]]*)\]|\{([^}]*)\}|<([^|>]*)\|([^>]*)>|Ꭿ')
    for m in pat.finditer(t):
        out.append(esc(t[i:m.start()]))
        if m.group(1) is not None:
            out.append(f'<span class="sup" title="supplied (not written in the cipher)">{esc(m.group(1))}</span>')
        elif m.group(2) is not None:
            out.append(f'<span class="del" title="written in the cipher, dropped">{esc(m.group(2))}</span>')
        elif m.group(3) is not None:
            c, n = m.group(3), m.group(4)
            out.append(f'<span class="subst" title="cipher: {esc(c) or "(nothing)"}">{esc(n) or "∅"}</span>')
        else:
            out.append('<span class="unk" title="loop-crossed glyph (the key\'s 2nd g form)">Ꭿ</span>')
        i = m.end()
    out.append(esc(t[i:]))
    s = ''.join(out)
    # small caps for names (runs of capitals of 2+ letters outside tags)
    def nm(m):
        w = m.group(0)
        if w in ('AGLA',) or len(w) >= 2:
            return f'<span class="nm">{w}</span>'
        return w
    parts = re.split(r'(<[^>]+>)', s)
    for k, part in enumerate(parts):
        if not part.startswith('<'):
            parts[k] = re.sub(r'\b[A-Z][A-Z\-]{1,}\b', nm, part)
    return ''.join(parts)

# ---------------------------------------------------------------- viewer pages
def tr_lines(p):
    out = []
    for i, l in enumerate(p['lines']):
        raw = l['raw']
        m = re.match(r'^(\d\d|F\d) ', raw)
        n = m.group(1) if m else str(i + 1)
        out.append(dict(n=n, text=l['text'], note=l['note']))
    return out

viewer = [dict(label='title page (scan 0009)', img='pages/title.jpg', meta='scan 0009',
               cap='Title page: EX DONO SAPIENTISSIMI COMITIS ST GERMAIN QUI ORBEM TERRARUM PER CUCURRIT, with the winged dragon. Plain Latin, not cipher.',
               lines=[], fr='', en='A gift of the most wise Count St. Germain, who travelled the whole world.')]
for p in pages:
    if p['page'] == 'p02':
        viewer.append(dict(label='orbit figure (scan 0013)', img='pages/orbit-figure.jpg', meta='scan 0013',
                           cap='The orbit (magic circle) referred to on p. 2: concentric circles, triangle, three suns, sigils. No cipher text.',
                           lines=[], fr='', en=''))
    pn = int(p['page'][1:])
    viewer.append(dict(label=f"p. {pn} (scan {p['scan']})", img=f"pages/{p['page']}.jpg",
                       meta=f"scan {p['scan']} · {p['orient']} · {p['info']}",
                       cap=('scan turned 180° for reading' if 'rot' in p['orient'] else 'shown as scanned'),
                       lines=tr_lines(p), figure=p.get('figure', []), fr=fr_html(FR[p['page']]), en=EN[p['page']]))

# ---------------------------------------------------------------- glyphs / key table
G = json.load(open(D('glyphs', 'glyphs.json'), encoding='utf-8'))
stream = ''.join(letters(l['text']) for p in pages for l in p['lines'])
cnt = Counter(stream)
n_pour = sum(l['text'].count('[pour]') for p in pages for l in p['lines'])
cnt_pour_adj = dict(cnt)
for ch in 'pour':
    cnt_pour_adj[ch] = cnt_pour_adj.get(ch, 0) - n_pour
CHASE_L = dict(e='a', a='b', s='c', r='d', t='e', n='f', i='g', u='h', o='i', l='j', d='k', c='l', p='m', m='n', v='o',
               b='p', q='q', g='r', **{'&': 's'}, f='t', h='u', j='v', x='x', z='w')
CHASE_MAP = {v: k for k, v in CHASE_L.items()}
CHASE_MAP.update(w='z', y='z', z='g')   # w = looped z, y = second z form, z = loop-crossed glyph (g?)

# (glyph-file name, letter shown, look-alike token, description, chase label override)
KEY = [
    ('a', 'a', '✡', 'six-pointed star'),
    ('b', 'b', 'Λ', 'inverted V'),
    ('c', 'c', 'Ʊ+', 'U with curled horns and a cross-bar; also written for s once (p. 1 <i>couc</i> = <i>sous</i>), and the key gives it as a second s form'),
    ('d', 'd', '∩', 'arch'),
    ('e', 'e', 'ʐ', 'hooked z'),
    ('f', 'f', 'Ɛ', 'open epsilon (the bound-in key draws it as “C”)'),
    ('g', 'g', 'ɿ', 'hooked stem (the key\'s first g form)'),
    ('h', 'h', 'sl', '“s” + tall stroke (the key\'s “SI”); on p. 44 also written for j (<i>touhours</i>, <i>he les</i>)'),
    ('i', 'i', 'ɜc', '“3c”; also stands for y and, once, j (<i>ie te</i> = <i>je te</i>, p. 3)'),
    ('i2', 'i', 'ꝁ', 'second i form, dagger-like (p. 3 <i>intelligence</i>, <i>ie te</i>; the key\'s “x” form)'),
    ('y', 'y', 'ɜ̈c', 'i glyph with dots or bar: ÿ (p. 38 <i>soÿez</i>); <i>ayant</i> also written with the plain i glyph'),
    ('j', 'j', 'ħ', 'slashed h-like glyph (<i>j\'ai</i>, <i>juste</i>, <i>Jacob</i>, JOTH, JANAEL)'),
    ('l', 'l', 'ʓ', 'ezh with a top loop and vertical stem'),
    ('m', 'm', 'ⱱ', 'hooked v'),
    ('n', 'n', '✗', 'saltire cross'),
    ('o', 'o', 'ꝏ', 'two crossed loops; with circumflex or tilde for the vocative Ô'),
    ('p', 'p', 'φ', 'phi'),
    ('q', 'q', 'φ̂', 'phi with a hat; with a tilde = <i>qu\'</i> (p. 12, p. 43)'),
    ('r', 'r', 'θ', 'circle with dot and slash'),
    ('s', 's', 'ꙋ', 'double-bowled “ȣ”'),
    ('t', 't', 'ϛ', 'stigma-like hook'),
    ('u', 'u', 'ẋ', 'cross with dot and loop'),
    ('v', 'v', 'Ƶ', 'barred z with a loop on top'),
    ('v2', 'v', 'ŧ', 'upright, dagger-like v (p. 29 <i>vous</i>)'),
    ('x', 'x', 'ʒ+', '“3” with a cross'),
    ('z', 'z', 'ƺ', 'looped z (the key\'s z): <i>Moze</i>, <i>soyez</i>, ZANODA, ZALATMA, and <i>il z a</i> (sic) on p. 30'),
    ('z2', 'z', 'ɥ', 'second z: loop and slanting stem with a V-shaped tail (<i>allez</i> ×2, <i>retirez</i>, ARIZ, CALZAS, ZEBOTH)'),
    ('G2', 'g?', 'Ꭿ', 'loop-crossed “A”: the key\'s second g form; only in names (SORIᎯIS, BAᎯORA, PEDIUBAᎯ, SAᎯ)'),
    ('et', '&', '&', '“et” ligature'),
    ('pour', 'pour', 'φ̃ᵒʳ', 'φ with tilde and small o, r: the key\'s “per” sign, used for <i>pour</i>'),
    ('dapos', "d'", '∩̆', 'd with a breve: <i>d\'</i> (<i>d\'or &amp; d\'argent</i>)'),
]
CHASE_OF = {'z': 'w', 'z2': 'y', 'G2': 'z', 'y': 'g', 'i2': 'g', 'v2': 'o', 'pour': 'm+…', 'dapos': 'k', 'et': 's'}
def count_for(name, L):
    if name == 'pour':
        return n_pour
    if name == 'et':
        return cnt.get('&', 0)
    if name in ('i2', 'v2', 'z2', 'G2', 'dapos'):
        return None
    c = cnt.get(name, 0)
    if name in ('p', 'o', 'u', 'r'):
        c -= n_pour
    return c
rows = []
for name, L, tok, desc in KEY:
    imgs = ''.join(f'<img class="gimg" src="glyphs/{e["file"]}" alt="{esc(L)}" title="p. {int(e["page"][1:])}, line {e["line"]}">' for e in G[name])
    c = count_for(name, L)
    ch = CHASE_OF.get(name, CHASE_L.get(L, ''))
    rows.append(f'<tr><td class="L">{esc(L)}</td><td>{imgs}</td><td class="num">{"" if c is None else c}</td>'
                f'<td class="mono">{esc(ch)}</td><td class="mono" style="font-size:1.05rem">{esc(tok)}</td><td class="small">{desc}</td></tr>')
KEYTABLE = ('<table class="keytab"><tr><th>letter</th><th>glyph (manuscript examples; hover for page/line)</th><th class="num">count</th>'
            '<th>Chase 1873</th><th>token</th><th>notes</th></tr>' + ''.join(rows) + '</table>'
            '<p class="small">Counts: the letters in the glyph transcription (z counts both z forms; i counts both i forms and y; v both v forms; g includes the 4 loop-crossed glyphs). k and w do not occur. '
            f'Total {len(stream) - 3 * n_pour} glyph signs, {n_pour} of them <i>pour</i> signs. The other word signs are counted under their letters.</p>')
key_classes = [dict(name=n, letter=('&' if n == 'et' else L), token=t, label=re.sub('<[^>]+>', '', d)) for n, L, t, d in KEY]

# ---------------------------------------------------------------- typescript differences
TS = [
    ('1', 'Moze', 'MOSE', ''), ('1', 'en Asie', 'en Aie', ''),
    ('3', 'Béros &amp; Sanconiaton', 'Bérose et Sanchoniaton', ''),
    ('3', '<i>ie</i> te donne (= je te donne)', 'et te donneront', '“I give thee”'),
    ('3', 'afin que tu feras usage', 'afin que tu en fasses usage', ''),
    ('4', 'diamants', 'DIAMENTS', ''),
    ('6', 'le soleil, la terre &amp; la lune', 'LE SOLEIL et la LIUNE et la TERRE', ''),
    ('7', 'que tu vois ici ci', 'QUE TU VOIS ICY', ''),
    ('8', 'un vase propre, n\'importe de quelle matière', 'un Vase Propre, il n\'importe la Matière', ''),
    ('9', 'par qui toutes choses ont été faites', 'ONT ETES CREES', ''),
    ('9', 'tout phantôme', 'TOUT MECHANT HOMME', '“all phantoms”'),
    ('13', 'comme au[x] jours des cérémonies des sacrifices', 'comme aux Jours de Cérémonies des Sacrifices', ''),
    ('15', 'tu remettras à ton lévite la figure', 'tu mettras à ton Lévite la Figure', ''),
    ('20', 'présider aux h<sup>=</sup> [heures] de la nuit', 'Présider aux ...... de la Nuit', '“the hours of the night”'),
    ('21–23', 'THERRUB, ILIBAPAC, AMIGABIREL, PEDIUBAᎯ', 'CHERUB, LLIBAPAC, AMIJABIREL, PEDI-UBAL', ''),
    ('25–28', 'ZALATMA … CALZAS … ZANODA, EL, MIHOLES, HOLAE, ZEBOTH, NOLIC, SAᎯ &amp; NOTAMMARGATET', 'VALATMA … CALGAS … GANODA, EL, MIOLES, HOLAC; MEBOTH, NOLIC, SAET et NOTAMARGATET', ''),
    ('26', 'toutes choses ont été faites', 'Toutes Choses ont étées faites', ''),
    ('28', 'qui est le Seigneur Dieu élevé', 'qui est le Signe du Dieu Elevé', '“the Lord God exalted”'),
    ('29', 'si vous m\'en jugé digne = pureté de mon âme = par la = (“par la” written after <i>âme</i>)', 'si Vous m\'en jugez digne par la Pureté de mon Ame', ''),
    ('31', 'je vous demande ces faveurs', 'Je vous le demande ces Faveurs', ''),
    ('32', 'Z &amp; V quand m\'a compris: (red Z and V)', '--......... (left out)', ''),
    ('32', '<i>pruo</i> [pour] la préservation', 'par la Préservation', ''),
    ('33', 'par le nom de JOTH', 'Par le Nom de Loth', '“By the name Joth”'),
    ('33', 'pour la délivrance de Jacob', 'Par la Délivrance de Jacob', ''),
    ('33', 'SOIGAD, ZANODA, THEOS', 'SOIGAD, HANODA, THEOS', ''),
    ('34', 'Tout-Puissant', 'Rout-Puissant', ''),
    ('40', 'que tu as obten[u] d\'espérer', 'que tu as osé espéré', '“obtained hope”'),
    ('43', 'Allez, allez en paix', 'ALLEZ en PAIX', ''),
    ('44', 'lorsque je les rappellerai', 'QUAND JE les RAPPELLERAI', ''),
    ('44', '(no ending word; six small stars)', 'FIN', ''),
]
TSDIFF = ('<table><tr><th>page</th><th>cipher reads</th><th>typescript has</th><th>Word 1979</th></tr>'
          + ''.join(f'<tr><td class="num">{p}</td><td>{c}</td><td>{esc(t)}</td><td class="small">{w}</td></tr>' for p, c, t, w in TS)
          + '</table>')

# ---------------------------------------------------------------- names
NAMES = [
    ('17', 'NOTOMARGATET', 'NOTOMARGATET', 'NOTAMARGATET'), ('17', 'ZANODA', 'FANODA', 'YANODA'), ('17', 'MIOLE', 'MIOLE', ''),
    ('17', 'ALAG', 'ALAG', ''), ('18', 'SOTHIO', 'SOTHIA', 'AOTHIO'), ('18', 'SORIᎯIS', 'SORILIS', 'SORIDIS'),
    ('18', 'APHAL', 'APHAL', ''), ('18', 'AGEMO', 'AGEMO', ''), ('18', 'THOBASSA', 'THOBASSA', ''),
    ('18', 'ARIZ', 'ARIL', 'ARIF'), ('19', 'BAᎯORA', 'BAHORA', 'BADORA'),
    ('21', 'LEAMAN', 'LEAMAN', ''), ('21', 'LECIAB', 'LECIAB', ''), ('21', 'BATRANAVIO', 'BATRANAVIO', 'LATRANAVIO'),
    ('21', 'RIBRAL', 'RIBRAL', ''), ('21', 'TELARO', 'TELARO', ''),
    ('22', 'ELANA', 'ELANA', ''), ('22', 'LEPAB', 'LEPAB', ''), ('22', 'USTAEL', 'USTAEL', ''),
    ('22', 'THERRUB', 'CHERUB', 'THAERRUB'), ('22', 'SOTARECO', 'SOTARECO', ''), ('22', 'ILIBAPAC', 'LLIBAPAC', 'ILIBAPAC'),
    ('23', 'LEIA', 'LEIA', 'ELIA'), ('23', 'ELINA', 'ELINA', ''), ('23', 'AMIGABIREL', 'AMIJABIREL', 'AMIGABIREL'),
    ('23', 'PEDIUBAᎯ', 'PEDI-UBAL', 'PEDINBAD'), ('24', 'FIALECHAM', 'FIALECHAM', ''), ('24', 'CHARSIEL', 'CHARSIEL', ''),
    ('25', 'ZALATMA', 'VALATMA', 'YALATINA'), ('25', 'LEMIROT', 'LEMIROT', ''), ('25', 'LECIAB', 'LECIAB', 'LESIAB'),
    ('25', 'TELAR', 'Telar', ''), ('25', 'HERIBAG', 'HERIBAG', ''), ('25', 'ARNOVIO', 'ARNOVIO', 'ARNAVIO'),
    ('25', 'TRABA', 'TRABA', ''), ('25', 'AIOT', 'AIOT', 'ARIOT'), ('25', 'ANIEL', 'ANIEL', ''), ('25', 'LEDIMAT', 'LEDIMAT', ''),
    ('26', 'JANAEL', 'JANAEL', 'YANAEL'), ('26', 'CALZAS', 'CALGAS', 'CALMAS'), ('26', 'LEASO', 'LEASO', ''),
    ('26', 'VIANOEL', 'VIANOEL', ''), ('27', 'ZANODA', 'GANODA', 'IANODA'), ('27', 'EL', 'EL', ''),
    ('27', 'MIHOLES', 'MIOLES', 'MIHOLES'), ('27', 'HOLAE', 'HOLAC', 'HOLAE'), ('27', 'ZEBOTH', 'MEBOTH', 'MEBOTH'),
    ('28', 'NOLIC', 'NOLIC', ''), ('28', 'SAᎯ', 'SAET', '(NOLIC)SAZ'), ('28', 'NOTAMMARGATET', 'NOTAMARGATET', 'NOTAMMARGATEL'),
    ('32', 'AGLA', "Agla", ''), ('33', 'JOTH', 'Loth', 'Joth'), ('33', 'SOIGAD', 'SOIGAD', ''), ('33', 'ZANODA', 'HANODA', 'YANADA'),
    ('33', 'THEOS', 'THEOS', ''), ('33–34', 'NOTAMMARGA-TET', 'NOTAMMARGA, TET', ''), ('39', 'THEOS', 'THEOS', ''),
    ('7 fig.', 'ALPHA &amp; OMEGA', '—', ''), ('13 fig.', 'AGLA, AGLA, TETRGAMMATON (sic)', '—', ''),
]
def nmcell(c):
    s = c if '&' in c else esc(c)
    return s.replace('Ꭿ', '<span class="unk">Ꭿ</span>')
def norm(x):
    return re.sub(r'[^A-Z?]', '', re.sub(r'<[^>]+>|&amp;', '', x).upper().replace('Ꭿ', '?'))
def ts_cell(t, c):
    bad = t != '—' and norm(t) != norm(c)
    sty = ' style="color:var(--warn)"' if bad else ''
    return f'<td class="mono"{sty}>{esc(t)}</td>'
NAMESTAB = ('<table><tr><th>page</th><th>cipher (this reading)</th><th>typescript</th><th>Word 1979</th></tr>'
            + ''.join(f'<tr><td class="num">{p}</td><td class="mono"><b>{nmcell(c)}</b></td>{ts_cell(t, c)}'
                      f'<td class="mono small">{esc(w) if w else ""}</td></tr>' for p, c, t, w in NAMES)
            + '</table><p class="small">Typescript readings that differ from the cipher are in orange. Word\'s readings are from the English on Iona Miller\'s site; a blank Word cell means his reading agrees with the typescript or was not checked.</p>')

# ---------------------------------------------------------------- chase
CH = json.load(open(D('data', 'chase_results.json'), encoding='utf-8'))
ls = CH['lines']
pick = ls[:5] + ls[len(ls) // 2 - 2: len(ls) // 2 + 2] + ls[-3:]
CHS = ('<table><tr><th class="num">sim.</th><th>Chase 1873 (OCR)</th><th>decoded with his labels</th><th>this transcription</th></tr>'
       + ''.join(f'<tr><td class="num">{l["r"]:.2f}</td><td class="mono small">{esc(l["chase"])}</td><td class="mono small">{esc(l["dec"])}</td><td class="mono small">{esc(l["mine"])}</td></tr>' for l in pick)
       + f'</table><p class="small">Five best, four median and three worst aligned lines. In the decoded column, “+” is the et-sign. All {CH["n"]} are in data/chase_results.json.</p>')
chase_map_txt = ' '.join(f'{k}={v}' for k, v in sorted(CHASE_MAP.items()) if k != 'x') + ' (w = looped z, y = second z, z = loop-crossed glyph)'

# glyph boxes count
NGL = sum(len(v) for v in json.load(open(D('data', 'glyph_boxes_auto.json'), encoding='utf-8')).values())

DATA = dict(viewer=viewer, pages=[dict(page=p['page'], fr=fr_html(FR[p['page']]), en=EN[p['page']]) for p in pages],
            glyphs=G, keyClasses=key_classes, chaseMap=CHASE_MAP)

tpl = open(D('template.html'), encoding='utf-8').read()
rep = {
    '%%DATA%%': json.dumps(DATA, ensure_ascii=False).replace('</', '<\\/'),
    '%%KEYTABLE%%': KEYTABLE, '%%TSDIFF%%': TSDIFF, '%%NAMES%%': NAMESTAB, '%%CHASE_SAMPLES%%': CHS,
    '%%CHASE_MEDIAN%%': f"{CH['median']:.2f}", '%%CHASE_N%%': str(CH['n']), '%%CHASE_80%%': f"{CH['ge80']:.0%}",
    '%%CHASE_90%%': f"{CH['ge90']:.0%}", '%%CHASE_FREQ%%': esc(CH['chase_freq']), '%%CHASE_MAP%%': esc(chase_map_txt),
    '%%NGLYPH%%': f'{NGL:,}',
}
for k, v in rep.items():
    tpl = tpl.replace(k, v)
left = re.findall(r'%%[A-Z_0-9]+%%', tpl)
assert not left, left
open(D('index.html'), 'w', encoding='utf-8').write(tpl)
print('index.html', len(tpl), 'bytes;', len(viewer), 'viewer pages;', NGL, 'glyph boxes')
