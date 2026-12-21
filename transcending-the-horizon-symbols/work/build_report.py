"""Build index.html: embeds the post text, per-word decryption details and essay order data."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import decode as D
import transpose as T

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
raw = open(os.path.join(ROOT, 'results/ciphertext.txt')).read()
lines = raw.split('\n')
L = [D.to_letters(l) for l in lines]
idx = [i for i, l in enumerate(L) if l.strip()]
header, s1, p2, p3, p4 = idx[:5]
closing = idx[5:]

SECTIONS = [
    ('line0', 'Line 1 (header)', [header], None, 0),
    ('line1', 'Line 2 (greeting)', [s1], 'VIGENERE', 2),
    ('para2', 'Paragraph A', [p2], None, 2),
    ('para3', 'Paragraph B', [p3], None, 1),
    ('para4', 'Paragraph C', [p4], None, 1),
    ('closing', 'Closing (3 lines)', closing, None, 'closing'),
]
KEY_SRC = {}
sections = []
prev = None
for name, label, lns, key, nhint in SECTIONS:
    sec = dict(name=name, label=label, lines=[])
    if name == 'line0':
        for li in lns:
            ws = []
            for gw, lw in zip(lines[li].split(' '), L[li].split(' ')):
                ws.append(dict(g=gw, c=lw, k='', p=lw, s=0, h=0))
            sec['lines'].append(ws)
        sec['key'] = ''
        sections.append(sec); prev = '\n'.join(L[li] for li in lns); continue
    if key is None:
        key = D.longest_first(prev)
    sec['key'] = key
    j = 0
    for li in lns:
        gws = lines[li].split(' '); lws = L[li].split(' ')
        nwords = len([x for x in lws if x])
        ws = []
        for wi, (gw, lw) in enumerate(zip(gws, lws)):
            if nhint == 'closing':
                sigma = li != closing[-1]
            else:
                sigma = wi < nwords - nhint
            kk = ''
            for ch in lw:
                if 'A' <= ch <= 'Z':
                    kk += key[(j + len(kk)) % len(key)]
            p, j = D.vig_dec_word(lw, key, j, sigma)
            ws.append(dict(g=gw, c=lw, k=kk, p=p, s=int(sigma), h=int(not sigma)))
        sec['lines'].append(ws)
    sections.append(sec)
    prev = '\n'.join(L[li] for li in lns)

# essay order data
essay = {}
for para, name in ((2, 'para2'), (3, 'para3'), (4, 'para4')):
    sec = next(s for s in sections if s['name'] == name)
    cw = [w['p'] for w in sec['lines'][0] if w['c']]
    groups, hint, order, where = T.restore(cw, para)
    pure = T.josephus(T.PARAMS[para]['n'], T.PARAMS[para]['k'])
    essay[name] = dict(groups=groups, hint=hint, order=order,
                       where={str(k): v for k, v in where.items()},
                       params={k: (list(v) if isinstance(v, tuple) else v) for k, v in T.PARAMS[para].items()},
                       first_diff=next((i for i, (a, b) in enumerate(zip(order, pure)) if a != b), None))

counts = {}
for ch in raw:
    if ch in D.CP437:
        counts[ch] = counts.get(ch, 0) + 1

data = dict(raw=raw, sections=sections, essay=essay, cp=D.CP437, elim=D.ELIM, counts=counts)
tpl = open(os.path.join(ROOT, 'work/report_template.html')).read()
html = tpl.replace('%%DATA%%', json.dumps(data, ensure_ascii=False))
open(os.path.join(ROOT, 'index.html'), 'w').write(html)
print('wrote index.html', len(html))

# ---- static answer block -------------------------------------------------
def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def sec_text(name, sigma_only=None):
    s = next(x for x in sections if x['name'] == name)
    out = []
    for ln in s['lines']:
        parts = []; run = []
        for w in ln:
            if not w['c']:
                continue
            if w['h']:
                run.append(esc(w['p'])); continue
            if run:
                parts.append('<span class="hint">' + ' '.join(run) + '</span>'); run = []
            parts.append(esc(w['p']))
        if run:
            parts.append('<span class="hint">' + ' '.join(run) + '</span>')
        out.append(' '.join(parts))
    return out
hdr = sections[0]['lines'][0]
hdr_html = ' '.join(f'<b>{esc(w["p"][0])}</b>{esc(w["p"][1:])}' for w in hdr if w['c'])
ans = [f'<p class="hdr">{hdr_html}</p>', f'<p>{sec_text("line1")[0]}</p>']
for name in ('para2', 'para3', 'para4'):
    e = essay[name]
    txt = ' '.join(esc(' '.join(g)) if g else '<span class="gap" title="empty slot: no words in the ciphertext">[…]</span>' for g in e['groups'])
    ans.append(f'<p>{txt} <span class="hint">{esc(" ".join(e["hint"]))}</span></p>')
cl = sec_text('closing')
ans.append(f'<p>{cl[0]}<br>{cl[1]}</p>')
ans.append(f'<p>{cl[2]}</p>')
html = open(os.path.join(ROOT, 'index.html')).read().replace('%%ANSWER%%', '\n'.join(ans))
open(os.path.join(ROOT, 'index.html'), 'w').write(html)
print('answer block inserted')
