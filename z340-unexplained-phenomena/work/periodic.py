"""Periodic bigram repeats (period 19 peak, mirrored period 15) and Kasiski 78: explain with the solution."""
import numpy as np, os, sys, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
from nulls import CS, perm_symbols
rng = np.random.default_rng(9)
NS = 5000
SIM = perm_symbols(rng, NS)
PTI = z.PT_INDEX
def per_counts(s, P=range(1, 171)):
    out = []
    for p in P:
        c = collections.Counter(zip(s[:-p], s[p:]))
        out.append(sum(v - 1 for v in c.values() if v > 1))
    return np.array(out)
def mirror(s):
    s = np.asarray(s).reshape(20, 17)[:, ::-1].reshape(-1)
    return s
obs = per_counts(CS); obsm = per_counts(mirror(CS))
sims = np.array([per_counts(SIM[i]) for i in range(1000)])
simsm = np.array([per_counts(mirror(SIM[i])) for i in range(1000)])
res = {'periods': list(range(1, 171)), 'obs': obs.tolist(), 'obs_mirror': obsm.tolist(),
       'null_mean': sims.mean(0).tolist(), 'null_mean_mirror': simsm.mean(0).tolist(),
       'null_q95': np.quantile(sims, .95, axis=0).tolist()}
for p in (1, 19, 15, 39, 29, 78):
    print(f'period {p}: obs {obs[p-1]} null {sims[:, p-1].mean():.2f}±{sims[:, p-1].std():.2f} p={((sims[:, p-1] >= obs[p-1]).mean()):.4f} | mirrored obs {obsm[p-1]} null {simsm[:, p-1].mean():.2f} p={((simsm[:, p-1] >= obsm[p-1]).mean()):.4f}')
res['p19_p'] = float((sims[:, 18] >= obs[18]).mean())
res['p15m_p'] = float((simsm[:, 14] >= obsm[14]).mean())
res['max_over_periods_p'] = float((sims.max(1) >= obs.max()).mean())
print('max over periods obs', obs.max(), 'at', obs.argmax() + 1, 'p(null max >= obs max)=', res['max_over_periods_p'])
# which offsets are plaintext-adjacent?
def pt_adjacent_fraction(off, mirror_=False):
    n = adj = 0
    for a in range(340 - off):
        b = a + off
        if mirror_:
            ra, ca = divmod(a, 17); rb, cb = divmod(b, 17); a2, b2 = ra * 17 + 16 - ca, rb * 17 + 16 - cb
        else:
            a2, b2 = a, b
        n += 1; adj += (PTI[b2] - PTI[a2] == 1)
    return adj, n
print('period 19: plaintext-adjacent pairs', pt_adjacent_fraction(19), ' mirrored period 15:', pt_adjacent_fraction(15, True), ' period 1:', pt_adjacent_fraction(1))
# composition of the 37 period-19 repeats
c = collections.defaultdict(list)
for a in range(340 - 19): c[(z.C[a], z.C[a + 19])].append(a)
rep_pairs = {k: v for k, v in c.items() if len(v) > 1}
adj = sum(sum(1 for a in v if PTI[a + 19] - PTI[a] == 1) for v in rep_pairs.values())
tot = sum(len(v) for v in rep_pairs.values())
print('period-19 repeated bigram occurrences:', tot, 'of which plaintext-adjacent:', adj)
res['p19_occ_total'] = tot; res['p19_occ_ptadj'] = adj
# Kasiski 78: same-symbol pairs at distance 78 and their plaintext offsets
k78 = [(a, a + 78) for a in range(340 - 78) if z.C[a] == z.C[a + 78]]
offs = collections.Counter((PTI[b] - PTI[a]) for a, b in k78)
print('Kasiski 78 doublets:', len(k78), 'plaintext offsets:', dict(offs))
sim78 = (SIM[:, :-78] == SIM[:, 78:]).sum(1)
print('78 doublets null', sim78.mean(), sim78.std(), 'p', (sim78 >= len(k78)).mean())
res['k78'] = dict(obs=len(k78), null_mean=float(sim78.mean()), p=float((sim78 >= len(k78)).mean()), pt_offsets=dict((str(k), v) for k, v in offs.items()))
allk = np.array([(SIM[:, :-d] == SIM[:, d:]).sum(1) for d in range(1, 171)]).T
obsk = np.array([(CS[:-d] == CS[d:]).sum() for d in range(1, 171)])
res['kasiski_obs'] = obsk.tolist(); res['kasiski_null_mean'] = allk.mean(0).tolist()
zk = (obsk - allk.mean(0)) / allk.std(0)
res['kasiski_max_z_p'] = float(((allk - allk.mean(0)) / allk.std(0)).max(1).__ge__(zk.max()).mean())
print('Kasiski: max z', zk.max(), 'at', zk.argmax() + 1, 'look-elsewhere p', res['kasiski_max_z_p'])
json.dump(res, open(os.path.join(z.HERE, '..', 'results', 'periodic.json'), 'w'))
