"""Build a solver stream: cipher groups as their numbers, clear-text letters as symbols 1000+letter (fixed).
usage: mkstream.py OUT [--noclear] [--fix keyfile] -> writes OUT (numbers) and OUT.fix (-fixsym args)"""
import sys, os, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tx import parse
from show import load_key


def letters(s):
    s = unicodedata.normalize('NFD', s)
    return [c for c in s.lower() if 'a' <= c <= 'z']


def stream(lines, clear=True):
    out = []
    for lab, toks in lines:
        for t in toks:
            if t[0] == 'c':
                out.append(t[1])
            elif t[0] == 'w' and clear:
                out += [1000 + ord(c) - 97 for c in letters(t[1])]
    return out


if __name__ == '__main__':
    outp = sys.argv[1]
    clear = '--noclear' not in sys.argv
    s = stream(parse(), clear)
    open(outp, 'w').write(' '.join(map(str, s)) + '\n')
    fixes = [f'{1000+i}={chr(97+i)}' for i in range(26)]
    if '--fix' in sys.argv:
        k = load_key(sys.argv[sys.argv.index('--fix') + 1])
        fixes += [f'{n}={v}' for n, v in k.items() if len(v) == 1 and v.isalpha()]
    open(outp + '.fix', 'w').write(' '.join('-fixsym ' + f for f in fixes) + '\n')
    print(len(s), 'symbols;', len(fixes), 'fixed')
