"""Statistics for the agriculture-book glyph note (r/codes 1yv09ev).
Reads results/glyphs.json, writes results/stats.json and prints a summary.
Null model: shuffles of the same glyph multiset (2000 per test), plus
homophonic encipherments of English prose of the same length and symbol count."""
import json, os, random, math, re
from collections import Counter, defaultdict
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
gl = json.load(open(HERE + '/results/glyphs.json'))
lines = {k: [g[0] for g in v] for k, v in gl.items()}
blue = [t for k, v in lines.items() if k[0] == 'B' for t in v]
black = [t for k, v in lines.items() if k[0] == 'K' for t in v]
seq = blue + black

COARSE = {'TRID': 'TRI', 'TRIF': 'TRI', 'ATRI': 'TRI', 'SQD': 'SQ', 'RBD': 'RB', 'EREV': 'RB', 'LB': 'C',
          'DIAMF': 'DIAM', 'PAR2': 'PAR3', 'MV': 'MZ', 'MR': 'MZ', 'MBOLD': 'MZ', 'PI2': 'PIM', 'PI': 'PIM',
          'H': 'HBAR', 'ZL': 'ZT', 'Z3': 'ZT', 'PQ': 'ZT', 'Z7': 'ZT', 'AARR': 'LAM', 'AARCH': 'LAM',
          'LAMF': 'LAM', 'LAMDD': 'LAM', 'HCIRC': 'THETA', 'OCURL': 'THETA', 'FDOTI': 'FDOT', 'FDOTT': 'FDOT',
          'ODOT': 'EYE', 'BULL': 'EYE', 'OBAR': 'O', 'OSL': 'O', 'SIG': 'O', 'JJ': 'SEVN', 'JBOX': 'SEVN',
          'FT': 'F4', 'FP': 'F', 'WR': 'W', 'TILH': 'TIL', 'NI': 'TIL', 'PIH': 'PIM', 'DE': 'PIM', 'SEV7': 'SEVN',
          'SQX': 'SQ', 'SQH': 'SQF', 'PSI': 'YR', 'CHI': 'OTH', 'LOOP': 'OTH', 'ETA': 'NFLAG', 'ONE': 'BAR',
          'G8': 'EIGHT', 'B13': 'THREE', 'E3': 'THREE', 'HCUR': 'HH', 'DAG': 'DIAM', 'CROSSO': 'EYE', 'SQRT': 'V'}
coarse = [COARSE.get(t, t) for t in seq]


def basic(s):
    c = Counter(s); N = len(s)
    ic = sum(n * (n - 1) for n in c.values()) / (N * (N - 1))
    H = -sum(n / N * math.log2(n / N) for n in c.values())
    return {'N': N, 'types': len(c), 'singletons': sum(1 for n in c.values() if n == 1),
            'max_share': round(max(c.values()) / N, 4), 'IC': round(ic, 5), 'IC_x_types': round(ic * len(c), 3),
            'entropy_bits': round(H, 3), 'multiplicity': round(len(c) / N, 3)}


def ngram_repeats(s, n, breaks=None):
    """number of distinct n-grams occurring 2+ times (not crossing block boundary)"""
    c = Counter()
    for i in range(len(s) - n + 1):
        if breaks and any(i < b < i + n for b in breaks): continue
        c[tuple(s[i:i + n])] += 1
    return sum(1 for v in c.values() if v >= 2), c


def doubles(s):
    return sum(1 for a, b in zip(s, s[1:]) if a == b)


def near_repeats(s, d):
    """same-symbol pairs at distance 1..d"""
    return sum(1 for i in range(len(s)) for k in range(1, d + 1) if i + k < len(s) and s[i] == s[i + k])


def null_compare(s, fn, trials=2000, seed=1):
    rng = random.Random(seed); obs = fn(s); vals = []
    t = list(s)
    for _ in range(trials):
        rng.shuffle(t); vals.append(fn(t))
    vals = np.array(vals)
    return {'observed': obs, 'null_mean': round(float(vals.mean()), 2), 'null_sd': round(float(vals.std()), 2),
            'p_ge': round(float((vals >= obs).mean()), 4), 'p_le': round(float((vals <= obs).mean()), 4)}


# English homophonic control: same length, same number of symbols, homophones allocated ~ letter frequency
def english_text(nchars, rng):
    src = open(HERE + '/work/control_english.txt').read().upper()
    letters = re.sub('[^A-Z]', '', src)
    st = rng.randrange(0, len(letters) - nchars)
    return letters[st:st + nchars]


def homophonic(pt, nsym, rng):
    freq = Counter(pt); letters = sorted(freq, key=lambda x: -freq[x])
    alloc = {l: 1 for l in letters}
    left = nsym - len(letters)
    while left > 0:  # D'Hondt allocation proportional to frequency
        l = max(letters, key=lambda x: freq[x] / (alloc[x] + 1)); alloc[l] += 1; left -= 1
    syms = {}; k = 0
    for l in letters:
        syms[l] = list(range(k, k + alloc[l])); k += alloc[l]
    return [rng.choice(syms[l]) for l in pt]


def main():
    out = {}
    out['basic_fine'] = basic(seq); out['basic_coarse'] = basic(coarse)
    out['basic_blue'] = basic(blue); out['basic_black'] = basic(black)
    cb, ck = Counter(blue), Counter(black)
    shared = set(cb) & set(ck)
    out['blue_black'] = {'blue_types': len(cb), 'black_types': len(ck), 'shared_types': len(shared),
                         'tokens_in_shared_types_blue': sum(cb[t] for t in shared) / len(blue),
                         'tokens_in_shared_types_black': sum(ck[t] for t in shared) / len(black)}
    allt = sorted(set(seq)); vb = np.array([cb[t] for t in allt]); vk = np.array([ck[t] for t in allt])
    out['blue_black']['freq_correlation'] = round(float(np.corrcoef(vb, vk)[0, 1]), 3)
    # null for shared types: split the full sequence at random into 325/257
    rng = random.Random(7); sh = []
    for _ in range(2000):
        t = list(seq); rng.shuffle(t); a, b = set(t[:len(blue)]), set(t[len(blue):]); sh.append(len(a & b))
    out['blue_black']['shared_types_null_mean'] = round(float(np.mean(sh)), 1)

    br = [len(blue)]
    rep = {}
    for n in range(2, 7):
        r, c = ngram_repeats(seq, n, br)
        nc = null_compare(seq, lambda s, n=n: ngram_repeats(s, n, br)[0])
        rep[n] = nc
        rep[n]['repeated'] = [(' '.join(k), v) for k, v in c.most_common() if v >= 2][:15]
    out['repeats_fine'] = rep
    out['doubles'] = null_compare(seq, doubles)
    out['near_repeats_d5'] = null_compare(seq, lambda s: near_repeats(s, 5))
    out['near_repeats_d2'] = null_compare(seq, lambda s: near_repeats(s, 2))

    # English homophonic controls: how many repeated n-grams does real language give at this size?
    rng = random.Random(11); ctrl = defaultdict(list)
    for _ in range(200):
        pt = english_text(len(seq), rng); ct = homophonic(pt, len(set(seq)), rng)
        for n in range(2, 5): ctrl[n].append(ngram_repeats(ct, n)[0])
        ctrl['doubles'].append(doubles(ct)); ctrl['near5'].append(near_repeats(ct, 5))
    out['english_homophonic_controls'] = {str(k): {'mean': round(float(np.mean(v)), 2), 'sd': round(float(np.std(v)), 2)}
                                          for k, v in ctrl.items()}

    # positions of the longest exact repeats
    longest = []
    for n in range(8, 2, -1):
        _, c = ngram_repeats(seq, n, br)
        for k, v in c.items():
            if v >= 2:
                pos = [i for i in range(len(seq) - n + 1) if tuple(seq[i:i + n]) == k]
                longest.append({'n': n, 'gram': ' '.join(k), 'positions': pos})
        if longest: break
    out['longest_repeats'] = longest
    json.dump(out, open(HERE + '/results/stats.json', 'w'), indent=1)
    for k, v in out.items():
        print(k, json.dumps(v)[:600])


if __name__ == '__main__':
    main()
