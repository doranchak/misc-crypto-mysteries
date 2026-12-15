"""dec.py IDX SPEC : decode one transcribed notice with a table/shift spec; prints transcription and decoding.
SPEC: T<n> (library table), T<n>i (inverse), c26-<k>/c25-<k> (Caesar), a26+<k>/a25+<k> (Atbash), N<n> (number table),
or a literal map like 'a=b,c=d'. Words that are plain French (in lexicon) and digit-free are left unchanged unless --all."""
import sys, json, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from screen import load_trans, clean, good, caesar, atbash, AL26, AL25
lib = json.load(open('data/table_library.json'))
def mapping(spec):
    if spec.startswith('T'):
        inv = spec.endswith('i'); i = int(spec[1:].rstrip('i'))
        m = {}
        for c, p in lib[i]['pairs']:
            p = p.lower().split('/')[0]; c = c.lower()
            if inv:
                if len(p) == 1 and p not in m: m[p] = c
            else:
                m[c] = '' if p in ('nulle',) else p
        return m
    if spec[:3] in ('c26', 'c25'): return caesar(int(spec[4:]), AL26 if spec[1:3] == '26' else AL25)
    if spec[:3] in ('a26', 'a25'): return atbash(int(spec[4:]), AL26 if spec[1:3] == '26' else AL25)
    return dict(x.split('=') for x in spec.split(','))
def main():
    idx = int(sys.argv[1]); spec = sys.argv[2]; allw = '--all' in sys.argv
    r = load_trans()[idx]; t = clean(r['text'])
    print(r['date'], r['sig'], '|', r['text'])
    if spec.startswith('N'):
        m = {int(c): p.lower().split('/')[0] for c, p in lib[int(spec[1:])]['pairs']}
        out = re.sub(r'\d+(?:\.\d+)+|\d+', lambda g: '[' + ''.join(m.get(int(x), '?') for x in re.split(r'\.', g.group(0)) if x) + ']', t)
        print('=>', out); return
    m = mapping(spec)
    def rep(g):
        w = g.group(0); lw = w.lower()
        if not allw and lw.isalpha() and (good(lw) and len(lw) > 1): return w
        return '[' + ''.join(m.get(c, c) for c in lw) + ']'
    print('=>', re.sub(r"[A-Za-z0-9]+", rep, t))
if __name__ == '__main__': main()
