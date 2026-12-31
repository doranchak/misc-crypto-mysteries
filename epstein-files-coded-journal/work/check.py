"""Decode a transcription file (pairs of T/B rows) and diff against reference text.
Glyph-ambiguous pairs in this hand at 96 dpi (h/n, I/l/i/j, u/v, g/q) are folded before diffing;
'#' = unreadable letter (matches anything of the same length)."""
import sys, re, os
sys.path.insert(0, os.path.dirname(__file__))
from railfence import decode
import difflib
FOLD = str.maketrans({'h': 'n', 'l': 'i', 'j': 'i', 'v': 'u', 'q': 'g'})

def read_pairs(path):
    pairs, cur = [], []
    for l in open(path):
        l = l.rstrip('\n')
        if l.startswith('# ') or l.strip() == '#': continue
        if l.strip() == '':
            if cur: pairs.append(cur); cur = []
        else: cur.append(l.replace(' ', ''))
    if cur: pairs.append(cur)
    return pairs

def letters(s):
    return re.sub(r'[^a-z0-9?]', '', s.lower().replace('#', '?'))

def decoded(path):
    return [decode(p[0], p[1] if len(p) > 1 else '') for p in read_pairs(path)]

def compare(dec_text, ref_text, quiet=False):
    A = letters(dec_text); R = letters(ref_text)
    Af, Rf = A.translate(FOLD), R.translate(FOLD)
    sm = difflib.SequenceMatcher(None, Af, Rf, autojunk=False)
    out = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal': continue
        if tag == 'replace' and set(Af[i1:i2]) == {'?'} and i2 - i1 == j2 - j1: continue
        out.append(f'{tag:7s} @{i1:4d}  ...{A[max(0,i1-10):i1]}[{A[i1:i2]}|{R[j1:j2]}]{A[i2:i2+10]}')
    return sm.ratio(), out

if __name__ == '__main__':
    dec = decoded(sys.argv[1])
    for k, d in enumerate(dec): print(f'{k+1:2d}: {d}')
    if len(sys.argv) > 2:
        ref = open(sys.argv[2]).read()
        r, out = compare(''.join(dec), ref)
        print('ratio %.3f' % r); print('\n'.join(out))
