# Diagnostics for surveys B and C, and a JSON dump the report's visualizers use.
import sys, hashlib, re, json
D, OUT = sys.argv[1], sys.argv[2]
seal = lambda s: hashlib.sha256(s.encode('ascii')).hexdigest()[:32].upper()
A = 'E2A9AC01790F41333E3BBB5F0AF5BDA6'
ring = bytes.fromhex(re.search(r'OBSERVATIONS\s+([0-9a-fA-F]+)', open(D + '/B-Rain.txt').read()).group(1))
N = len(ring); KB = int(A[:8], 16)
wins = []
for start in range(0, N, 9):
    w = 41 + (KB + start) % 149
    srt = sorted(ring[(start + k) % N] for k in range(w)); med = srt[(w-1)//2]
    wins.append([start, w, med, sum(abs(x - med) for x in srt)])
sB = ','.join(f'{m},{d}' for _, _, m, d in wins); B = seal(sB)
print('B windows', len(wins), 'widths', min(w[1] for w in wins), '-', max(w[1] for w in wins), 'seal', B)
# alternatives
def altB(f):
    o = []
    for n, start in enumerate(range(0, N, 9)):
        w, lo = f(n, start)
        srt = sorted(ring[(start + k) % N] for k in range(w)); med = srt[lo(w)]
        o += [med, sum(abs(x - med) for x in srt)]
    return seal(','.join(map(str, o)))
alts = {
 'i = start position (as read)': B,
 'i = window number': altB(lambda n, s: (41 + (KB + n) % 149, lambda w: (w-1)//2)),
 'upper median': altB(lambda n, s: (41 + (KB + s) % 149, lambda w: w//2)),
}
for k, v in alts.items(): print('  B %-32s %s %s' % (k, v, 'MATCH' if v.startswith('0F2D0E') else ''))
lines = open(D + '/C-Spindles.txt').read().split('OBSERVATIONS')[1].strip().split('\n')
first = lines[0].strip(); perm = list(map(int, lines[1].split())); M = len(perm)
KC = int(B[:8], 16)
seen = [False]*M; cyc_of = [None]*M; cycles = []
for s in range(M):
    if seen[s]: continue
    c = []; x = s
    while not seen[x]: seen[x] = True; c.append(x); x = perm[x]
    for k, x in enumerate(c): cyc_of[x] = (len(cycles), k)
    cycles.append(c)
print('C perm size', M, 'cycles', sorted(len(c) for c in cycles))
def run(strokes, inverse=False):
    res = []
    for q in range(1, 65):
        s = (KC + q*q) % M; ci, k = cyc_of[s]; c = cycles[ci]
        res.append(c[(k + (-strokes if inverse else strokes)) % len(c)])
    return res
S = int(first) + KC
outC = run(S); C = seal(','.join(map(str, outC)))
altsC = {'10^41 + K strokes, forward (as read)': C,
         'first line as binary (2^41) + K': seal(','.join(map(str, run(int(first, 2) + KC)))),
         '10^41 strokes without K': seal(','.join(map(str, run(int(first))))),
         'inverse direction': seal(','.join(map(str, run(S, True))))}
for k, v in altsC.items(): print('  C %-40s %s %s' % (k, v, 'MATCH' if v.startswith('E7B50A') else ''))
print('SEALS', A, B, C)
starts = [(KC + q*q) % M for q in range(1, 65)]
json.dump({'ring': list(ring), 'KB': KB, 'windows': wins, 'B': B, 'B_alts': alts,
           'perm': perm, 'KC': KC, 'strokes': str(S), 'starts': starts, 'finals': outC,
           'cycle_len_of_start': [len(cycles[cyc_of[s][0]]) for s in starts],
           'cycle_lengths': sorted(len(c) for c in cycles), 'C': C, 'C_alts': altsC}, open(OUT + '/surveys_bc.json', 'w'))
