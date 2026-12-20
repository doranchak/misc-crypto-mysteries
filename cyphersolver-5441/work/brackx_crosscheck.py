#!/usr/bin/env python3
"""Cross-check the D.157 decode against Michael Brackx's key of 28 Oct 2026.

Brackx rebuilt the autumn-1635 key from 13 period cipher/decipherment pairs (cyphersolver issue #183),
before the original key sheet (AHNOB C.53 D.1 fol. 90) was transcribed and before anyone read D.157.
His table K (gist dec1635.py, MIT) is re-created here from the file's text (the downloaded script is
not executed). For every D.157 group whose label exists in both labelings we compare his value with
the sheet value. Labels that differ between the two transcription conventions (Uhook, q_i, tt, Fcurve,
nomenclator letters such as muh/ons) cannot be compared without the image and are listed apart.

Run: python3 -I work/brackx_crosscheck.py
"""
import json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
ROOT = os.path.dirname(HERE)

src = open(os.path.join(ROOT, 'src', 'gist', 'dec1635.py'), encoding='utf-8').read()
K = {}
for v in 'aeiou':  # the two loops at the top of dec1635.py
    K['x' + v] = 'l' + v; K['n' + v] = 'd' + v; K['l' + v] = 'p' + v; K['Z' + v] = 'v' + v
    K[v + 'r'] = 's' + v; K[v + 't'] = 'g' + v
for base, c in [(28, 'c'), (33, 'f'), (43, 'm'), (48, 'r'), (53, 't')]:
    for i, v in enumerate('aeiou'):
        K[str(base + i)] = c + v
body = re.search(r'add\("""(.*?)"""\)', src, re.S).group(1)
for pair in body.split(','):
    if '=' in pair:
        k, v = pair.strip().split('=', 1)
        K[k.strip()] = v.strip()

dec = json.load(open(os.path.join(ROOT, 'results', 'decode_d157.json'), encoding='utf-8'))


def n(s):
    s = unicodedata.normalize('NFD', s.lower().replace('ç', 'z'))
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    # spelling equivalences of the period: c-cedilla = z, b = v = u
    return re.sub(r'[^a-z]', '', s.replace('ç', 'z').replace('v', 'u').replace('b', 'u').replace('(', '').replace('-', ''))


agree, disagree, absent = [], [], []
for ln in dec['lines']:
    for g in ln['groups']:
        t = g['tok']
        if g['kind'] == 'null' or g['val'] is None:
            continue
        base = t.rstrip('^<')
        if base not in K:
            absent.append(t)
            continue
        bv, sv = n(K[base]), n(g['val'])
        if K[base].endswith('-'):  # Brackx gives a stem only (necesari-): compare as prefix
            pass
        elif t.endswith('<') or t.endswith('^'):
            bv = bv[:-1] + sv[-1] if bv and bv[-1] in 'aeiou' else bv
        ok = bv == sv or sv.startswith(bv) or bv.startswith(sv)
        (agree if ok else disagree).append((g['pos'], t, K[base], g['val']))

print('groups compared:', len(agree) + len(disagree))
print('agree:', len(agree), ' disagree:', len(disagree), ' label not in Brackx table:', len(absent))
for d in disagree:
    print('  disagree', d)
from collections import Counter
print('labels absent from Brackx table:', dict(Counter(absent)))
json.dump({'agree': agree, 'disagree': disagree, 'absent': absent},
          open(os.path.join(ROOT, 'results', 'brackx_crosscheck.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
