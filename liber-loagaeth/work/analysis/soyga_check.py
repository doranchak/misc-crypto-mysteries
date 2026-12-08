#!/usr/bin/env python3
"""Verify the four 'Tables of Soyga' at the end of Sl. 3189 (Peterson's transcription) against the
Soyga generating rule recovered from the data itself:

    cell[r][c] = cell[r-1][c] + g(cell[r][c-1])   (mod 23, Latin alphabet a b c d e f g h i k l m n o p q r s t u x y z)

g (one shift value per letter) is fitted by majority vote over all four tables. Row 1 follows
cell[1][c] = h(cell[1][c-1]) with a separate successor map h. Each cell is then predicted from its
transcribed left and upper neighbours; a single bad cell produces a characteristic triple of
failures (itself, the cell to its right, the cell below), which locates it. We report predicted
corrections. Case (capitals) is ignored; v=u, j=i.

Usage: python3 soyga_check.py <sl3189.htm> <out.json>
"""
import collections
import html
import json
import re
import sys

A = 'abcdefghiklmnopqrstuxyz'


def num(ch):
    ch = ch.lower().replace('v', 'u').replace('j', 'i').replace('w', 'u')
    return A.index(ch) if ch in A else None


def parse(src):
    s = open(src, encoding='latin-1').read().replace('\r', '')
    out = {}
    for t in range(1, 5):
        i = s.find('NAME="s%d"' % t)
        j = s.find('NAME="s%d"' % (t + 1)) if t < 4 else len(s)
        rows = {}
        for pre in re.findall(r'<PRE[^>]*>(.*?)</PRE>', s[i:j], re.S | re.I):
            for ln in pre.split('\n'):
                ln = html.unescape(re.sub(r'<[^>]+>', '', ln))
                m = re.match(r'\s*(\d+)\.\s*(.*)', ln)
                if m:
                    rows[int(m.group(1))] = m.group(2).split()
        out['table%d' % t] = [rows[k] for k in sorted(rows)]
    return out


def fit(tables):
    g = collections.defaultdict(collections.Counter)
    h = collections.defaultdict(collections.Counter)
    for T in tables.values():
        for r in range(len(T)):
            for c in range(1, len(T[r])):
                x, l = num(T[r][c]), num(T[r][c - 1])
                if x is None or l is None:
                    continue
                if r == 0 or r == 36:
                    h[A[l]][A[x]] += 1
                    continue
                if c >= len(T[r - 1]):
                    continue
                u = num(T[r - 1][c])
                if u is None:
                    continue
                g[A[l]][(x - u) % 23] += 1
    G = {k: v.most_common(1)[0][0] for k, v in g.items()}
    Gsupport = {k: [v.most_common(1)[0][1], sum(v.values())] for k, v in g.items()}
    H = {k: v.most_common(1)[0][0] for k, v in h.items()}
    return G, Gsupport, H


def check(T, G, H):
    R = len(T)
    pred_ok = []
    bad = []
    for r in range(R):
        row = []
        for c in range(len(T[r])):
            if c == 0:
                row.append(None); continue
            x, l = num(T[r][c]), num(T[r][c - 1])
            if r in (0, 36):
                p = H.get(A[l]) if l is not None else None
                ok = (p == (A[x] if x is not None else None))
            else:
                if c >= len(T[r - 1]):
                    row.append(None); continue
                u = num(T[r - 1][c])
                if None in (x, l, u) or A[l] not in G:
                    row.append(None); continue
                p = A[(u + G[A[l]]) % 23]
                ok = p == A[x]
            row.append(ok)
        pred_ok.append(row)
    # locate single-cell errors: failure at (r,c) together with failures at (r,c+1) and (r+1,c)
    def f(r, c):
        return 0 <= r < R and 0 <= c < len(pred_ok[r]) and pred_ok[r][c] is False
    for r in range(R):
        for c in range(len(pred_ok[r])):
            if not f(r, c):
                continue
            right = f(r, c + 1) or c + 1 >= len(T[r])
            below = f(r + 1, c) or r + 1 >= R or r + 1 == 36
            if right and below:
                # predicted value from neighbours
                if r in (0, 36):
                    p = H.get(A[num(T[r][c - 1])])
                else:
                    p = A[(num(T[r - 1][c]) + G[A[num(T[r][c - 1])]]) % 23]
                bad.append({'row': r + 1, 'col': c + 1, 'transcribed': T[r][c], 'rule_says': p})
    n = sum(1 for row in pred_ok for v in row if v is not None)
    k = sum(1 for row in pred_ok for v in row if v)
    return {'cells_checked': n, 'cells_consistent': k, 'located_errors': bad,
            'fail_map': [''.join('.' if v is None else ('o' if v else 'X') for v in row) for row in pred_ok]}


def row_consistency(row, above, G):
    ok = 0
    for c in range(1, min(len(row), len(above))):
        x, l, u = num(row[c]), num(row[c - 1]), num(above[c])
        if None in (x, l, u) or A[l] not in G:
            continue
        ok += (A[(u + G[A[l]]) % 23] == A[x])
    return ok


def indels(T, G):
    """rows (other than the first of each 36-row block) whose consistency with the row above
    jumps when one cell is deleted or one rule-predicted cell is inserted"""
    out = []
    for r in range(1, len(T)):
        if r == 36:
            continue
        above, row = T[r - 1], T[r]
        base = row_consistency(row, above, G)
        best = (base, None)
        for c in range(1, len(row)):
            cand = row[:c] + row[c + 1:]
            sc = row_consistency(cand, above, G)
            if sc > best[0] + 3:
                best = (sc, ('delete', c + 1, row[c]))
        for c in range(1, len(row) + 1):
            l, u = num(row[c - 1]), (num(above[c]) if c < len(above) else None)
            if None in (l, u) or A[l] not in G:
                continue
            ins = A[(u + G[A[l]]) % 23]
            cand = row[:c] + [ins] + row[c:]
            sc = row_consistency(cand, above, G)
            if sc > best[0] + 3:
                best = (sc, ('insert', c + 1, ins))
        if best[1]:
            out.append({'row': r + 1, 'len': len(row), 'edit': best[1][0], 'col': best[1][1], 'letter': best[1][2],
                        'consistent_before': base, 'consistent_after': best[0]})
    return out


def main():
    tables = parse(sys.argv[1])
    G, Gs, H = fit(tables)
    out = {'alphabet': A, 'g_shift_by_left_letter': G, 'g_support': Gs, 'row1_successor': H, 'tables': {}}
    for name, T in tables.items():
        res = check(T, G, H)
        col1 = ''.join(r[0] for r in T)
        res['first_column'] = col1
        res['rows'] = len(T)
        res['row_lengths'] = sorted(set(len(r) for r in T))
        res['grid'] = [' '.join(r) for r in T]
        res['indels'] = indels(T, G)
        out['tables'][name] = res
        print(name, 'rows', len(T), 'checked', res['cells_checked'], 'consistent', res['cells_consistent'],
              '%.1f%%' % (100 * res['cells_consistent'] / res['cells_checked']), 'located single-cell errors', len(res['located_errors']), 'row indels', len(res['indels']))
    print('g:', ' '.join('%s%d' % (k, G[k]) for k in A if k in G))
    print('support (agree/total):', ' '.join('%s%d/%d' % (k, *Gs[k]) for k in A if k in Gs))
    print('row-1 successor:', H)
    json.dump(out, open(sys.argv[2], 'w'), indent=1)


if __name__ == '__main__':
    main()
