#!/usr/bin/env python3
"""Compare Peterson's leaf 9a (Sl. 3189 f. 17r, 'Pagesgem') with my blind reading of Casaubon's 1659
engraving ("A Specimen of the Tables or Book of ENOCH", TFR 1659, between pp. [plate]).

Usage: python3 compare_tfr.py <peterson_parsed.json> <tfr_9a_reading.txt> <out.json>

Each row of the reading is merged from two overlapping half-row readings. Rows are aligned with
difflib. Differences are classified as
  col36 : the engraving's column-36 letter equals Peterson's column-36 letter one row lower
          (a one-row vertical offset of that column, rows ~10-40)
  sub   : single-letter substitution
  indel : insertion/deletion (letters shifted within the row)
"""
import difflib
import json
import sys


def merged_rows(path):
    rows = {}
    for ln in open(path):
        if ln.startswith('#') or not ln.strip():
            continue
        n, L, R = ln.rstrip('\n').split('\t')
        L = L.replace(' ', ''); R = R.replace(' ', '')
        best = 0
        for k in range(1, 7):
            if L[-k:] == R[:k]:
                best = k
        rows[int(n)] = L + R[best:]
    return rows


def main():
    pet = {r['id']: r for r in json.load(open(sys.argv[1]))}['l9a']
    P = [''.join(c['ch'] for c in r) for r in pet['rows']]
    E = merged_rows(sys.argv[2])
    E = [E[i] for i in range(1, 50)]
    diffs = []
    same = 0
    for r in range(49):
        p, e = P[r], E[r]
        sm = difflib.SequenceMatcher(None, p.lower(), e.lower(), autojunk=False)
        for tag, a1, a2, b1, b2 in sm.get_opcodes():
            if tag == 'equal':
                same += a2 - a1
                continue
            kind = 'sub' if (tag == 'replace' and a2 - a1 == b2 - b1) else 'indel'
            for k in range(max(a2 - a1, b2 - b1)):
                col = a1 + k + 1
                pc = p[a1 + k] if a1 + k < a2 else ''
                ec = e[b1 + k] if b1 + k < b2 else ''
                kd = kind
                if kind == 'sub' and col == 36 and r + 1 < 49 and ec.lower() == P[r + 1][35].lower():
                    kd = 'col36'
                if ec == '?':
                    kd = 'unreadable'
                diffs.append({'row': r + 1, 'col': col, 'peterson': pc, 'engraving': ec, 'kind': kd})
    kinds = {}
    for d in diffs:
        kinds[d['kind']] = kinds.get(d['kind'], 0) + 1
    pairs = {}
    for d in diffs:
        if d['kind'] == 'sub':
            k = '%s>%s' % (d['peterson'].lower(), d['engraving'].lower())
            pairs[k] = pairs.get(k, 0) + 1
    out = {'peterson_rows': P, 'engraving_rows': E, 'diffs': diffs, 'kinds': kinds,
           'sub_pairs': sorted(pairs.items(), key=lambda x: -x[1]), 'cells_equal': same, 'cells': 2401}
    json.dump(out, open(sys.argv[3], 'w'), indent=1)
    print('equal cells', same, 'of 2401; diff kinds', kinds)
    print('substitution pairs (peterson>engraving):', out['sub_pairs'])


if __name__ == '__main__':
    main()
