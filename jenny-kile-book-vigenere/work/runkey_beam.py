# Ciphertext-only running-key attack: beam search over plaintext WORDS (word gaps of the
# ciphertext are taken as the plaintext's word gaps) while the key is scored as spaceless
# English with a char 5-gram LM. Prints scores, the rank of the posted answer and the top-1 only.
# usage: python3.11 -I runkey_beam.py <lm5.npz> <wordlist> <beam> <beta> [gamma] [ciphertext]
# beta = weight of the word-unigram log-prob, gamma = weight of a spaceless char-LM on the plaintext
# (plaintext context runs across word gaps)
import sys, numpy as np, json
Z = np.load(sys.argv[1]); L5, L4, L3, L2, L1 = Z['L5'], Z['L4'], Z['L3'], Z['L2'], Z['L1']
B, beta = int(sys.argv[3]), float(sys.argv[4])
gamma = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
CT = sys.argv[6] if len(sys.argv) > 6 else "sisewep fkpa mgka zyx tigshy sx e dixa alv ezze swtskkmnjgc"
TRUE = "realize life ends one minute at a time and live accordingly".split()
words, freqs = [], []
for line in open(sys.argv[2]):
    w, f = line.split()
    if not w.isalpha(): continue
    if len(w) == 1 and w not in ('a', 'i'): continue
    words.append(w); freqs.append(float(f))
freqs = np.array(freqs); lp_all = np.log(freqs / freqs.sum())
bylen = {}
for w, l in zip(words, lp_all):
    bylen.setdefault(len(w), []).append((w, l))
slots = CT.split()
cands = []
for s in slots:
    lst = bylen[len(s)]
    W = np.array([[ord(ch) - 97 for ch in w] for w, _ in lst], dtype=np.int64)
    lw = np.array([l for _, l in lst])
    c = np.array([ord(ch) - 97 for ch in s])
    K = (c[None, :] - W) % 26
    cands.append(([w for w, _ in lst], K, lw, W))
true_idx = []
for j, w in enumerate(TRUE):
    true_idx.append(cands[j][0].index(w) if w in cands[j][0] else None)
print('candidate counts per slot:', [len(c[0]) for c in cands], ' posted words in list:', [i is not None for i in true_idx])

# slot 0: no left context
names, K0, lw0, W0 = cands[0]
tabs = [L1, L2, L3, L4]
def lm_noctx(seq):
    sc = np.zeros(len(seq))
    for t in range(seq.shape[1]):
        if t < 4: sc += tabs[t][tuple(seq[:, i] for i in range(t + 1))]
        else: sc += L5[tuple(seq[:, i] for i in range(t - 4, t + 1))]
    return sc
tot = lm_noctx(K0) + beta * lw0 + gamma * lm_noctx(W0)
order = np.argsort(-tot)[:B]
beam_score = tot[order]; beam_tail = K0[order][:, -4:]; beam_ptail = W0[order][:, -4:]; beam_path = [[int(i)] for i in order]
def rank_of_true(paths, upto):
    tgt = true_idx[:upto + 1]
    for r, pth in enumerate(paths):
        if pth == tgt: return r
    return None
log = [{'slot': 0, 'true_rank': rank_of_true(beam_path, 0), 'best': float(beam_score[0])}]
for j in range(1, len(slots)):
    names, K, lw, W = cands[j]
    n, Lj = K.shape
    tot = beam_score[:, None] + beta * lw[None, :]
    def S(i):  # position i in tail(4)+fragment, broadcast to (B,n)
        return beam_tail[:, i][:, None] if i < 4 else K[:, i - 4][None, :]
    def P(i):
        return beam_ptail[:, i][:, None] if i < 4 else W[:, i - 4][None, :]
    for t in range(Lj):
        tot = tot + L5[S(t), S(t + 1), S(t + 2), S(t + 3), S(t + 4)]
        if gamma: tot = tot + gamma * L5[P(t), P(t + 1), P(t + 2), P(t + 3), P(t + 4)]
    flat = tot.ravel()
    k = min(B, flat.size)
    top = np.argpartition(-flat, k - 1)[:k]
    top = top[np.argsort(-flat[top])]
    bi, ci = top // n, top % n
    full = np.concatenate([beam_tail[bi], K[ci]], axis=1)
    beam_tail = full[:, -4:]; beam_score = flat[top]
    beam_ptail = np.concatenate([beam_ptail[bi], W[ci]], axis=1)[:, -4:]
    beam_path = [beam_path[b] + [int(c)] for b, c in zip(bi, ci)]
    log.append({'slot': j, 'true_rank': rank_of_true(beam_path, j), 'best': float(beam_score[0])})
    print(f'slot {j:2d} ({slots[j]}): best {beam_score[0]:8.2f}  posted-answer prefix rank: {log[-1]["true_rank"]}')
top1 = ' '.join(cands[j][0][i] for j, i in enumerate(beam_path[0]))
ok = beam_path[0] == true_idx
print('top-1 equals posted answer:', ok)
if ok: print('top-1 plaintext:', top1)
if len(sys.argv) <= 6: json.dump({'beam': B, 'beta': beta, 'gamma': gamma, 'log': log, 'top1_is_posted': ok}, open(f'../results/beam_B{B}_beta{beta}_gamma{gamma}.json', 'w'), indent=1)
# how the top few beams differ from the posted answer (slot numbers and the differing words only)
tr = rank_of_true(beam_path, len(slots) - 1)
for r in range(min(5, len(beam_path))):
    d = [(j, cands[j][0][i]) for j, i in enumerate(beam_path[r]) if i != true_idx[j]]
    print(f'rank {r}: score {beam_score[r]:8.2f}  differs from posted in slots {[x[0] for x in d]}: {[x[1] for x in d] if len(d) <= 2 else "(more than 2 words)"}')
