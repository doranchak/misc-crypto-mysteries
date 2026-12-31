"""Draft per-row readings (plaintext with spaces) for a transcription file.
Spaces are copied from the DOJ reference text wherever the decoded letters align with it.
usage: mkread.py trans/X.txt ref/Y.txt [more refs...]  -> prints one reading per row pair"""
import sys, os, re, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from railfence import decode
from check import read_pairs, FOLD

CLEAN = True
def main(tpath, rpaths):
    pairs = read_pairs(tpath)
    decs = [decode(p[0], p[1] if len(p) > 1 else '') for p in pairs]
    ref = ' '.join(open(r).read() for r in rpaths)
    # letters of ref with "space before" flags
    rl, rsp, rch = [], [], []
    sp = True
    for c in ref:
        if c.isalnum():
            rl.append(c.lower()); rsp.append(sp); rch.append(c); sp = False
        elif c.isspace() or c in '-/':
            sp = True
    # decoded letters with (row, idx)
    dl, pos = [], []
    for k, d in enumerate(decs):
        for i, c in enumerate(d):
            if c.isalnum() or c == '#':
                dl.append(c.lower()); pos.append((k, i))
    A = ''.join(dl).translate(FOLD); R = ''.join(rl).translate(FOLD)
    sm = difflib.SequenceMatcher(None, A, R, autojunk=False)
    space_before = set(); fix = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1 and (CLEAN or True)):
            for a, b in zip(range(i1, i2), range(j1, j2)):
                if rsp[b]: space_before.add(pos[a])
                if CLEAN:
                    if A[a] == R[b]: fix[pos[a]] = rch[b]
                    elif dl[a] == '#': fix[pos[a]] = '[' + rch[b] + ']'
    for k, d in enumerate(decs):
        out = []
        for i, c in enumerate(d):
            if (k, i) in space_before and out: out.append(' ')
            out.append(fix.get((k, i), c))
            if not (c.isalnum() or c == '#') and i + 1 < len(d) and c not in "'":
                pass
        s = ''.join(out)
        s = re.sub(r'([.,!?;:])(?=[A-Za-z0-9#])', r'\1 ', s)
        print(s)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
