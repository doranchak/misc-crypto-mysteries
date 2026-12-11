#!/usr/bin/env python3
"""Build ../index.html from template.html and the key in ../solve.py.

The decrypted passage is copyrighted (Life of Pi), so only its opening sentences go
into the page; everything else is key material (tables of single words and codes).
"""
import html, json, os, re, sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import solve as S  # noqa: E402

E = html.escape
words = S.load_words()
buf, toks, four = S.decrypt(S.CT, words)
restored = ' '.join(S.restore(t[2]) for t in toks)
assert S.encrypt(restored) == S.CT, 'round trip failed'

nlit = sum(1 for t in toks if t[0] == 'lit'); nref = len(toks) - nlit
four_seq = ['sh' if ('sh' in w and 'ea' not in w) else 'ea' for w in four]

# letter values 0..51 (flattened: a..z = 0..25, (a)..(z) = 26..51)
val = {p: (ord(c[1]) - 97 + 26 if c.startswith('(') else ord(c) - 97) for p, c in S.ENC.items()}

# ---- opening sentences (short quotation) ----
OPEN_CT = S.CT[:S.CT.index('nurv.') + 5]
ob, otoks, _ = S.decrypt(OPEN_CT, words)
opening_destroyed = ' '.join(t[2] for t in otoks)
opening_restored = ' '.join(S.restore(t[2]) for t in otoks)

# ---- worked example over the opening ----
rows = []
text = S.collapse(opening_restored.lower())
b = ''
for ptok, tok in zip(opening_restored.split(' '), text.split(' ')):
    if b: b += ' '
    f = b.find(tok)
    if f >= 0:
        e = '[%d]' % f; b += e
        host_start = b.rfind(' ', 0, f) + 1; host_end = b.find(' ', f)
        host = b[host_start:host_end if host_end >= 0 else None]
        hl = E(host[:f - host_start]) + '<mark>' + E(host[f - host_start:f - host_start + len(tok)]) + '</mark>' + E(host[f - host_start + len(tok):])
        rows.append((ptok, tok, '<span style="color:var(--blue)"><b>%s</b></span> <span style="color:var(--muted)">(in %s)</span>' % (e, hl), '&ndash;', e))
    else:
        b += tok
        coded = S.digraph_code(tok)
        c4 = ''.join('<b style="color:var(--accent)">%s</b>' % E(p.strip('\x00')) if p.startswith('\x00') else E(p)
                     for p in re.split(r'(\x00\d+\x00)', coded))
        rows.append((ptok, tok, 'new &rarr; written out', c4, S.scramble(coded)))
example = ['<table><tr><th>Plaintext token</th><th class="m">Step 2</th><th>Step 3</th><th class="m">Step 4</th><th class="m">Step 5 (ciphertext)</th></tr>']
for p, t2, t3, t4, t5 in rows:
    example.append('<tr><td class="m">%s</td><td class="m">%s</td><td>%s</td><td class="m">%s</td><td class="m"><b>%s</b></td></tr>'
                   % (E(p), E(t2), t3, t4, E(t5)))
example.append('</table>')

# ---- digraph table with example words from the decryption ----
lit_words = [S.restore(t[2]) for t in toks if t[0] == 'lit']
ex = defaultdict(list); cnt = Counter()
for t in toks:
    if t[0] != 'lit': continue
    w = t[2]
    for part in re.split(r'(\x00\d+\x00)', S.digraph_code(w)):
        if part.startswith('\x00'):
            code = part.strip('\x00')
            # which pair produced it
            cnt[code] += 1
for t in toks:
    if t[0] != 'lit': continue
    for w in re.findall(r"[a-z']+", t[2]):   # split paragraph joins such as 'kick!"he'
        i = 0
        while i < len(w):
            for d, c in S.DIGRAPHS:
                if w.startswith(d, i):
                    core = S.restore(w)
                    if core not in ex[d] and len(ex[d]) < 4: ex[d].append(core)
                    i += 2; break
            else:
                i += 1
dgt = ['<table><tr><th class="m">Code</th><th>Pair</th><th>Uses</th><th>Examples (literal words)</th></tr>']
for code in sorted(set(c for _, c in S.DIGRAPHS), key=int):
    pairs = [d for d, c in S.DIGRAPHS if c == code]
    dgt.append('<tr><td class="m"><b>%s</b></td><td class="m">%s</td><td>%d</td><td>%s</td></tr>' % (
        code, ' and '.join(pairs), cnt[code], '; '.join('%s: %s' % (d, ', '.join(E(x) for x in ex[d])) if len(pairs) > 1 else ', '.join(E(x) for x in ex[d]) for d in pairs)))
dgt.append('</table>')

# ---- uncoded pair counts ----
pc = Counter()
for chunk in re.findall(r'[a-z0-9()]+', re.sub(r'\[\d+\]', ' ', S.CT)):
    tt = S.TOK.findall(chunk)
    for a, c in zip(tt, tt[1:]):
        if a in S.DEC and c in S.DEC: pc[S.DEC[a] + S.DEC[c]] += 1

# ---- reference table ----
uses = Counter(t[1] for t in toks if t[0] == 'ref')
tokens_for = defaultdict(list)
for t in toks:
    if t[0] == 'ref' and t[2] not in tokens_for[t[1]]: tokens_for[t[1]].append(t[2])
rt = ['<table><tr><th class="m">[n]</th><th>Token (step-3 form)</th><th>Uses</th><th>First occurrence, in the step-3 text</th></tr>']
for n in sorted(uses):
    tl = tokens_for[n]
    hs = buf.rfind(' ', 0, n) + 1; he = buf.find(' ', n)
    host = buf[hs:he if he >= 0 else None]
    L = max(len(x) for x in tl)
    hl = E(host[:n - hs]) + '<mark>' + E(host[n - hs:n - hs + L]) + '</mark>' + E(host[n - hs + L:])
    shown = ', '.join('<code>%s</code>%s' % (E(x), ' (%s)' % E(S.restore(x)) if S.restore(x) != x else '') for x in tl)
    rt.append('<tr><td class="m"><b>[%d]</b></td><td>%s</td><td>%d</td><td class="m">%s</td></tr>' % (n, shown, uses[n], hl))
rt.append('</table>')

four_html = ' &middot; '.join('%d&nbsp;<b>%s</b>&nbsp;(%s)' % (i + 1, s, E(S.restore(w))) for i, (s, w) in enumerate(zip(four_seq, four)))
fix_html = ', '.join('%s&nbsp;&rarr;&nbsp;%s' % (E(k), E(v)) for k, v in sorted(S.FIX.items()) if k != 'l') + ', i&rsquo;l&nbsp;&rarr;&nbsp;i&rsquo;ll'

data = {
    'ct': S.CT, 'enc': S.ENC, 'val': val, 'digraphs': S.DIGRAPHS,
    'ref': {str(k): v for k, v in S.REF.items()}, 'refOcc': {str(k): v for k, v in S.REF_OCC.items()},
    'four': four_seq, 'fix': S.FIX, 'defaultDec': OPEN_CT,
    'defaultEnc': 'It was Christmas Eve, and the cipher maker shared a new puzzle. Each new word was written out, and each repeated word became a number.',
}

T = open(os.path.join(HERE, 'template.html')).read()
rep = {
    'NTOK': str(len(toks)), 'NLIT': str(nlit), 'NREF': str(nref), 'NDREF': str(len(uses)),
    'N4': str(len(four_seq)), 'N4EA': str(four_seq.count('ea')), 'N4SH': str(four_seq.count('sh')),
    'NCT': '{:,}'.format(len(S.CT)),
    'OPENING_DESTROYED': E(opening_destroyed), 'OPENING_RESTORED': E(opening_restored),
    'DIGRAPH_TABLE': '\n'.join(dgt), 'EXAMPLE_TABLE': '\n'.join(example), 'REF_TABLE': '\n'.join(rt),
    'FOUR_SEQ': four_html, 'FIX_LIST': fix_html,
}
for p in ['er', 'ng', 'ou', 'ar', 'ow', 'gh', 'ey', 'oi']:
    rep['PAIR_' + p] = str(pc[p])
for k, v in rep.items():
    T = T.replace('%%' + k + '%%', v)
left = re.findall(r'%%[A-Z_a-z0-9]+%%', T)
assert not left, left
T = T.replace('/*DATA*/', json.dumps(data, ensure_ascii=False).replace('</', '<\\/'))
open(os.path.join(ROOT, 'index.html'), 'w').write(T)
print('wrote index.html', len(T), 'bytes; tokens', len(toks), 'refs', nref, 'distinct', len(uses))
