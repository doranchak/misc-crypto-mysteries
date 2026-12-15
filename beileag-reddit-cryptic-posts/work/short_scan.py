"""Score rail fence / keyed columnar (all keys W<=8) / route decryptions of the two short scrambles with the 3-gram table.
Prints the top 10 per text (they are all gibberish, which is the point). Run: /opt/homebrew/bin/python3.11 short_scan.py"""
import os, sys, json, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from translib import *
from ngram import per_char
HERE = os.path.dirname(os.path.abspath(__file__))
out = []
for name, t in (('Beckoning', 'Hhel deZegtehpl netnuni'), ('Itrsiv iecntvai', 'Itrsiv iecntvai')):
    N = len(t); cands = {}
    for s0, lab in ((t, ''), (t[::-1], ' (reversed)')):
        gens = []
        for k in range(2, N):
            for off in range(2 * k - 2): gens.append(('rail k=%d off=%d' % (k, off), rail_perm(N, k, off)))
        for W in range(2, 9):
            for o in itertools.permutations(range(W)): gens.append(('columnar %s' % (o,), col_perm(N, list(o))))
        for Rr in range(2, N):
            if N % Rr == 0:
                rts = all_routes(Rr, N // Rr)
                for an, a in rts.items():
                    for bn, b in rts.items(): gens.append(('route %dx%d %s->%s' % (Rr, N // Rr, an, bn), route_perm(a, b)))
        for labp, perm in gens:
            cands.setdefault(apply_dec(s0, perm), labp + ' dec' + lab)
            cands.setdefault(apply_enc(s0, perm), labp + ' enc' + lab)
    best = sorted(cands, key=lambda c: per_char(c, 3), reverse=True)[:10]
    out.append('%s: %d distinct candidates; top 10 by 3-gram score (real short English phrases score about -3.1 to -4.0, so the score alone cannot pick a winner; none of these is made of words):' % (name, len(cands)))
    out += ['  %.3f  %r  %s' % (per_char(c, 3), c, cands[c]) for c in best]
print('\n'.join(out))
open(os.path.join(HERE, '../results/short_scan.txt'), 'w').write('\n'.join(out) + '\n')
