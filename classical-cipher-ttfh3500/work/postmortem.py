"""Post-mortem numbers for the report section 'Why the first attempt missed it'.
Run: /opt/homebrew/bin/python3.11 postmortem.py  -> ../results/postmortem.json"""
import json, os, random, sys
from collections import Counter
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from qg import Q, A
import solve
ct = open(os.path.join(HERE, 'ct.txt')).read().strip()
L = ct.replace('?', ''); n = len(L)
PT = solve.run(ct, 'dec').replace('?', '')
kp = solve.key_positions(n, solve.SLIPS)
def qscore(s):
    a = np.array([A.index(c) for c in s]); idx = ((a[:-3]*26+a[1:-2])*26+a[2:-1])*26+a[3:]
    return float(Q[idx].sum() / (len(s) - 3))
def ic(x):
    m = len(x); return sum(v*(v-1) for v in Counter(x).values())/(m*(m-1))*26 if m > 1 else 0
def colic(x, p): return sum(ic(x[j::p]) for j in range(p))/p
def colic_by(x, cls, p): return sum(ic(''.join(c for c, k in zip(x, cls) if k == j)) for j in range(p))/p
def blockIC(x, off, P):
    bl = [x[i:i+2] for i in range(off, len(x)-1, 2)]; co = pr = 0
    for j in range(P):
        c = Counter(bl[j::P]); m = len(bl[j::P]); co += sum(v*(v-1) for v in c.values()); pr += m*(m-1)
    return co/pr*676
out = {}
# 1. scores
noslip = solve.run(ct, 'dec', slips={}).replace('?', '')
out['score_true'] = round(qscore(PT), 3)
out['score_true_key_no_slips'] = round(qscore(noslip), 3)
segs = [(0, 86), (86, 185), (185, n)]
out['score_true_key_no_slips_by_segment'] = [round(qscore(noslip[a:b]), 3) for a, b in segs]
out['letters_correct_no_slips'] = sum(a == b for a, b in zip(noslip, PT))
# 2. period-3 IC raw vs realigned
out['p3_ic_raw'] = round(colic(L, 3), 3)
out['p3_ic_realigned'] = round(colic_by(L, kp, 3), 3)
out['plaintext_ic'] = round(ic(PT), 3)
out['p3_column_ic_raw'] = [round(ic(L[j::3]), 3) for j in range(3)]
out['p3_column_ic_realigned'] = [round(ic(''.join(c for c, k in zip(L, kp) if k == j)), 3) for j in range(3)]
# 3. odd/even + digraph
def oddeven(x): return round(colic(x[1::2], 3), 3), round(colic(x[0::2], 3), 3)
out['odd_even_p3_raw'] = oddeven(L)
out['digraph_ic_P3_raw'] = {'off0': round(blockIC(L, 0, 3), 2), 'off1': round(blockIC(L, 1, 3), 2)}
# realigned text: insert dummies so the key is strictly periodic
re_al = []
for i, c in enumerate(L):
    re_al += ['#'] * solve.SLIPS.get(i, 0); re_al.append(c)
R = ''.join(re_al)
def colic_skip(x, p):  # ignore '#'
    return sum(ic(x[j::p].replace('#', '')) for j in range(p))/p
out['odd_even_p3_realigned'] = (round(colic_skip(R[1::2], 3), 3), round(colic_skip(R[0::2], 3), 3))
# 4. simulation: same plaintext, random Quag III alphabets/keys, same slips
rng = random.Random(1)
def quag(pt, alpha, key, slips):
    kk = solve.key_positions(len(pt), slips)
    return ''.join(alpha[(alpha.index(c) + alpha.index(key[kk[i]])) % 26] for i, c in enumerate(pt))
obs_gap = out['odd_even_p3_raw'][0] - out['odd_even_p3_raw'][1]
obs_dg = out['digraph_ic_P3_raw']['off1'] - out['digraph_ic_P3_raw']['off0']
gaps, dgs, p3s, p3s_noslip = [], [], [], []
for t in range(2000):
    al = list(A); rng.shuffle(al); al = ''.join(al)
    key = ''.join(rng.choice(A) for _ in range(3))
    c = quag(PT, al, key, solve.SLIPS)
    o, e = colic(c[1::2], 3), colic(c[0::2], 3); gaps.append(abs(o - e))
    dgs.append(abs(blockIC(c, 1, 3) - blockIC(c, 0, 3))); p3s.append(colic(c, 3))
    p3s_noslip.append(colic(quag(PT, al, key, {}), 3))
out['sim_trials'] = 2000
out['sim_frac_oddeven_gap_ge_observed'] = round(sum(g >= abs(obs_gap) for g in gaps)/2000, 4)
out['sim_frac_digraph_offset_gap_ge_observed'] = round(sum(g >= abs(obs_dg) for g in dgs)/2000, 4)
out['sim_p3_ic_with_slips_median'] = round(float(np.median(p3s)), 3)
out['sim_p3_ic_without_slips_median'] = round(float(np.median(p3s_noslip)), 3)
out['sim_frac_noslip_p3_le_observed'] = round(sum(x <= out['p3_ic_raw'] for x in p3s_noslip)/2000, 4)
# 4b. conditional IC of the 2nd letter of each pair given (pair column, 1st letter), pairs from letter 1
def cond(x):
    pairs = [x[i:i+2] for i in range(1, len(x)-1, 2)]; g = {}
    for k, p in enumerate(pairs): g.setdefault((k % 3, p[0]), []).append(p[1])
    co = sum(sum(v*(v-1) for v in Counter(l).values()) for l in g.values()); pr = sum(len(l)*(len(l)-1) for l in g.values())
    return 26*co/pr
rng2 = random.Random(2); cv, cr = [], []
for t in range(1000):
    al = list(A); rng2.shuffle(al); al = ''.join(al); key = ''.join(rng2.choice(A) for _ in range(3))
    cv.append(cond(quag(PT, al, key, solve.SLIPS)))
    sh = list(PT); rng2.shuffle(sh); cr.append(cond(quag(''.join(sh), al, key, solve.SLIPS)))
out['cond_ic_observed'] = round(cond(L), 3)
out['cond_ic_sim_median'] = round(float(np.median(cv)), 3)
out['cond_ic_sim_frac_ge_observed'] = round(float(np.mean(np.array(cv) >= cond(L))), 3)
out['cond_ic_shuffled_plaintext_median'] = round(float(np.median(cr)), 3)
out['true_phase_per_letter'] = [(kp[i] - i) % 3 for i in range(n)]
# 5. D?GS
qi = [i for i, c in enumerate(ct) if c == '?']
li = [ct[:q].replace('?', '').__len__() for q in qi]   # letter index of the letter after each '?'
out['dgs'] = {'letter_index_before_q': [x-1 for x in li], 'key_pos_before_q': [kp[x-1] for x in li],
              'plain_around_q': [PT[x-1]+'?'+PT[x:x+2] for x in li], 'cipher_around_q': [L[x-1]+'?'+L[x:x+2] for x in li]}
# 6. long repeats
reps = []
for g in ['RBMG', 'MZQSSD', 'DUK']:
    pos = [i for i in range(n-len(g)+1) if L[i:i+len(g)] == g]
    reps.append({'gram': g, 'letter_pos': pos, 'plain': [PT[i:i+len(g)] for i in pos], 'key_pos': [kp[i] for i in pos],
                 'segments': [next(s for s, (a, b) in enumerate(segs) if a <= i < b) for i in pos]})
out['repeats'] = reps
# 7. blind block-phase detector: coincidences between blocks by residue of (j-i) mod 3
B = 27; nb = (n + B - 1)//B
M = []
for b1 in range(nb):
    row = []
    for b2 in range(nb):
        cnt = [0, 0, 0]; tot = [0, 0, 0]
        for i in range(b1*B, min(n, (b1+1)*B)):
            for j in range(b2*B, min(n, (b2+1)*B)):
                if i == j: continue
                r = (j - i) % 3; tot[r] += 1; cnt[r] += L[i] == L[j]
        row.append([round(cnt[r]/tot[r], 4) if tot[r] else 0 for r in range(3)])
    M.append(row)
out['block_size'] = B; out['block_residue_rates'] = M
# block phase: for each block, residue maximizing coincidences with all other blocks after aligning to block 0 iteratively
phase = [0]*nb
for it in range(10):
    for b in range(nb):
        best = None
        for r in range(3):
            s = 0
            for b2 in range(nb):
                if b2 == b: continue
                s += M[b][b2][(r - phase[b2]) % 3]   # same key when (j-i) = ph_b - ph_b2 (mod 3)
            if best is None or s > best[0]: best = (s, r)
        phase[b] = best[1]
out['blind_block_phase'] = phase
out['true_block_phase_majority'] = [Counter((kp[i] - i) % 3 for i in range(b*B, min(n, (b+1)*B))).most_common(1)[0][0] for b in range(nb)]
# 8. blind change-point localisation: per-letter log-likelihood of each phase given the
# coincidences with letters of other blocks (using the blind block phases), then Viterbi.
ks, kd = 0.066, 0.040
ph_letter = [phase[i//B] for i in range(n)]
for rnd in range(3):
    E = np.zeros((n, 3))
    for i in range(n):
        for j in range(n):
            if abs(j - i) < 3: continue
            same = L[i] == L[j]
            for r in range(3):
                inphase = (j - i) % 3 == (r - ph_letter[j]) % 3
                if inphase: E[i, r] += np.log(ks/kd) if same else np.log((1-ks)/(1-kd))
    pen = 12.0
    V = E[0].copy(); bp = []
    for i in range(1, n):
        cand = V[:, None] - pen*(1 - np.eye(3))   # from state a to b
        arg = cand.argmax(0); bp.append(arg); V = cand.max(0) + E[i]
    st = [int(V.argmax())]
    for arg in reversed(bp): st.append(int(arg[st[-1]]))
    ph_letter = st[::-1]
changes = [(i, ph_letter[i-1], ph_letter[i]) for i in range(1, n) if ph_letter[i] != ph_letter[i-1]]
out['blind_viterbi_changes'] = changes
out['blind_phase_per_letter'] = ph_letter
out['blind_viterbi_letters_with_true_phase'] = sum(((kp[i] - i) % 3 - (ph_letter[i] - ph_letter[0])) % 3 == 0 for i in range(n))

json.dump(out, open(os.path.join(HERE, '..', 'results', 'postmortem.json'), 'w'), indent=1)
for k, v in out.items():
    if k not in ('block_residue_rates', 'blind_phase_per_letter', 'true_phase_per_letter'): print(k, v)
