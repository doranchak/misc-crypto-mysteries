"""Statistics of the 454-digit shade cycle: digit counts, zeros, doubles, keypad-walk test,
shuffle controls, repeated motifs, lattice of repeats for the two observed line shifts.
Usage: analyze.py master.txt out.json"""
import json, sys, random, collections, math
M = open(sys.argv[1]).read().strip(); P = len(M); MM = M + M
out = {}
cnt = collections.Counter(M)
out['length'] = P
out['digit_counts'] = {d: cnt.get(d, 0) for d in '0123456789'}
# chi-square vs uniform over 10 digits
exp = P / 10
chi = sum((cnt.get(d, 0) - exp) ** 2 / exp for d in '0123456789')
out['chi2_uniform_10'] = round(chi, 1)
out['p_no_zero_if_random'] = 0.9 ** P
# cyclic transitions
pairs = [(M[i], M[(i + 1) % P]) for i in range(P)]
doubles = sum(a == b for a, b in pairs)
out['doubles'] = doubles
out['doubles_list'] = sorted(collections.Counter(a + b for a, b in pairs if a == b).items())
pos = {str(d): ((d - 1) // 3, (d - 1) % 3) for d in range(1, 10)}  # phone layout rows; numpad is a vertical mirror (same adjacency)
def adjacent(a, b):
    if a == b or a not in pos or b not in pos: return False
    (r1, c1), (r2, c2) = pos[a], pos[b]
    return max(abs(r1 - r2), abs(c1 - c2)) == 1
def orth(a, b):
    if a not in pos or b not in pos: return False
    (r1, c1), (r2, c2) = pos[a], pos[b]
    return abs(r1 - r2) + abs(c1 - c2) == 1
def stats(s):
    pr = [(s[i], s[(i + 1) % len(s)]) for i in range(len(s))]
    return (sum(adjacent(a, b) for a, b in pr) / len(pr), sum(orth(a, b) for a, b in pr) / len(pr),
            sum(abs(int(a) - int(b)) == 1 for a, b in pr) / len(pr))
adj, ort, numrow = stats(M)
out['keypad_king_adjacent_fraction'] = round(adj, 3)
out['keypad_orthogonal_fraction'] = round(ort, 3)
out['number_row_neighbour_fraction'] = round(numrow, 3)
random.seed(1)
sh = []
for _ in range(20000):
    l = list(M); random.shuffle(l); sh.append(stats(''.join(l)))
for k, name in enumerate(['king', 'orth', 'numrow']):
    vals = sorted(x[k] for x in sh)
    out[f'shuffle_{name}_mean'] = round(sum(vals) / len(vals), 3)
    out[f'shuffle_{name}_max'] = round(vals[-1], 3)
# uniform random 1-9 / 0-9 baselines (analytic): king adjacency on 3x3
nb = sum(adjacent(str(a), str(b)) for a in range(1, 10) for b in range(1, 10))
out['uniform_1to9_king_adjacent'] = round(nb / 81, 3)
# non-adjacent transitions (jumps)
jumps = collections.Counter(a + b for a, b in pairs if not adjacent(a, b) and a != b)
out['non_adjacent_transitions'] = sorted(jumps.items(), key=lambda x: -x[1])
# 1 next to 2 (u/0-Snap)
ones = [i for i in range(P) if M[i] == '1']
out['ones_next_to_2'] = f"{sum(1 for i in ones if '2' in (M[i-1], M[(i+1)%P]))}/{len(ones)}"
# frequent motifs
for n in (4, 6):
    c = collections.Counter(MM[i:i + n] for i in range(P))
    out[f'top_{n}grams'] = [(k, v) for k, v in c.most_common(12)]
# longest internal repeat (two different cyclic positions)
best = (0, None)
for n in range(4, 40):
    seen = {}; hit = None
    for i in range(P):
        s = MM[i:i + n]
        if s in seen: hit = (s, seen[s], i); break
        seen[s] = i
    if hit: best = (n, hit)
    else: break
out['longest_internal_repeat'] = best
# positions of motifs mentioned by commenters
for m in ['123654', '212365', '1212', '123654123654']:
    out['pos_' + m] = [i for i in range(P) if MM[i:i + len(m)] == m]
# lattice of identical content for a wrap shift w: (dr, dc) with dc == -w*dr (mod P), i.e. same digits dr lines down, dc columns right
def lattice(w):
    vs = []
    for dr in range(1, 80):
        dc = (-w * dr) % P
        if dc > P // 2: dc -= P
        if abs(dc) <= 40: vs.append((dr, dc))
    return vs
out['lattice_shift_329'] = lattice(329)
out['lattice_shift_251'] = lattice(251)
json.dump(out, open(sys.argv[2], 'w'), indent=1)
for k, v in out.items(): print(k, ':', v)
