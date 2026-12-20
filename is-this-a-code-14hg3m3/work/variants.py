# Grouping/merging variants of the transcription -> integer symbol sequences
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load
PAIRS = {'kk': ('ㄱ', 'ㄱ', 'ㄲ'), 'bb': ('ㅂ', 'ㅂ', 'ㅃ'), 'ss': ('ㅅ', 'ㅅ', 'ㅆ'), 'e': ('ㅓ', 'ㅣ', 'ㅔ'), 'ii': ('ㅣ', 'ㅣ', 'ǁ')}
MERGE = {'#': 'ㅒ', '†': 'ㅓ', '‡': 'ㅑ', 'ㅈ': 'ㅊ'}
def group(seq, rules):
    out = []; i = 0
    while i < len(seq):
        for a, b, c in rules:
            if seq[i] == a and i + 1 < len(seq) and seq[i + 1] == b:
                out.append(c); i += 2; break
        else:
            out.append(seq[i]); i += 1
    return out
def canonical(solver_merge=True):
    # canonical grouped reading from results/glyphs.json (gap-aware pairing); optional solver merges
    import json
    G = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'glyphs.json'), encoding='utf-8'))['glyphs']
    seq = [g['j'] for g in G]
    if solver_merge: seq = [{'ㄱ': 'ㄲ', 'ㅈ': 'ㅊ'}.get(g, g) for g in seq]
    return seq
def variant(pairs, merge=True, single_k_to_kk=True, extra_merge=None, canon=False):
    if canon: return canonical()
    L = load(); seq = []
    for k in sorted(L):
        s = L[k]
        if merge: s = [MERGE.get(g, g) for g in s]
        seq += s   # lines concatenated (text may run across line ends)
    seq = group(seq, [PAIRS[p] for p in pairs])
    if single_k_to_kk and 'kk' in pairs: seq = ['ㄲ' if g == 'ㄱ' else g for g in seq]
    if extra_merge: seq = [extra_merge.get(g, g) for g in seq]
    return seq
VARIANTS = {
    'A_kk_bb_ss_e': dict(pairs=['kk', 'bb', 'ss', 'e'], canon=True),
    'B_kk_bb_ss_e_ii': dict(pairs=['kk', 'bb', 'ss', 'e', 'ii']),
    'C_kk_e': dict(pairs=['kk', 'e']),
    'D_kk': dict(pairs=['kk']),
    'E_atomic': dict(pairs=[]),
    'F_kk_bb_ss': dict(pairs=['kk', 'bb', 'ss']),
    'G_all_unmerged': dict(pairs=['kk', 'bb', 'ss', 'e'], merge=False, single_k_to_kk=False),
}
if __name__ == '__main__':
    import collections
    for name, kw in VARIANTS.items():
        s = variant(**kw); c = collections.Counter(s)
        print(name, len(s), len(c))
