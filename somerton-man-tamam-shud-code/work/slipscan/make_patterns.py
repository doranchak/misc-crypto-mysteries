"""Write the pattern file for slipscan.c.
Usage: python3 make_patterns.py OUT THRESHOLD NSHUF [SEED]
Pattern 'code': the five pencilled lines as one path, in order, with
  - disputed glyphs as letter sets ([MW] [MWN] [IV] [GC] [BR], as in the earlier scan),
  - the struck line MLIAOI optional (line 1 may run straight on to line 3),
  - the crossed-out O of line 4 optional at no cost.
Patterns 'shufNN': the same structure with each line's letters shuffled within the line (null controls)."""
import random, sys
LINES = [('[MW]RGOABABD', 1, False), ('MLIAOI', 2, True), ('[MWN]TBIMPANETP', 3, False),
         ('MLIABOAIAQC', 4, False), ('[IV]TTMTSAMST[GC]A[BR]', 5, False)]
OPT_O = (3, 5)          # line index 3 (line 4), letter 5 (0-based) = the crossed-out O
def parse(p):
    out, i = [], 0
    while i < len(p):
        if p[i] == '[':
            j = p.index(']', i); out.append(p[i + 1:j]); i = j + 1
        else:
            out.append(p[i]); i += 1
    return out
def build(lines):
    pos = []          # (letters, lineno, preds)
    prev_end = []     # positions that may precede the next line
    for li, (letters, lineno, optional) in enumerate(lines):
        first = len(pos)
        for k, L in enumerate(letters):
            j = len(pos)
            preds = list(prev_end) if k == 0 else [j - 1]
            if (li, k - 1) == OPT_O:          # letter after the optional O may follow the letter before it
                preds.append(j - 2)
            pos.append((L, lineno, preds))
        last = len(pos) - 1
        prev_end = (prev_end + [last]) if optional else [last]
    return pos
def mask(letters):
    return sum(1 << (ord(c) - 65) for c in set(letters))
def write(f, name, pos, thr):
    f.write(f"P {name} {len(pos)} {thr}\n")
    for L, ln, preds in pos:
        f.write(f"{mask(L)} {ln} {len(preds)} {' '.join(map(str, preds))}\n")
if __name__ == '__main__':
    out, thr, nshuf = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
    rng = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1948)
    base = [(parse(p), ln, opt) for p, ln, opt in LINES]
    with open(out, 'w') as f:
        write(f, 'code', build(base), thr)
        for s in range(nshuf):
            sh = []
            for letters, ln, opt in base:
                l2 = letters[:]; rng.shuffle(l2); sh.append((l2, ln, opt))
            write(f, f'shuf{s:02d}', build(sh), thr)
            print(f'shuf{s:02d}', ' / '.join(''.join(x if len(x) == 1 else '[' + x + ']' for x in l) for l, _, _ in sh))
