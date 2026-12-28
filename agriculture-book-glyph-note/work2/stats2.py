"""Statistics for the real-photo transcription (results2/glyphs2.json), same tests as work/stats.py,
plus homophonic controls in Czech (the language of the show-through text) as well as English.
usage: stats2.py [CZECH_WORDS_TXT]   (diacritic-stripped Czech text; OpenSubtitles sample used here)"""
import json, os, random, re, sys
from collections import Counter, defaultdict
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE + '/work')
from stats import basic, ngram_repeats, doubles, near_repeats, null_compare, english_text, homophonic

gl = json.load(open(HERE + '/results2/glyphs2.json'))
lines = {k: [g[0] for g in v] for k, v in gl.items()}
blue = [t for k, v in lines.items() if k[0] == 'B' for t in v]
black = [t for k, v in lines.items() if k[0] == 'K' for t in v]
seq = blue + black
where = [f'{k}.{i + 1}' for k, v in lines.items() for i in range(len(v))]


def czech_text(nchars, rng, src):
    st = rng.randrange(0, len(src) - nchars)
    return src[st:st + nchars].upper()


def main():
    out = {'basic': basic(seq), 'basic_blue': basic(blue), 'basic_black': basic(black)}
    cb, ck = Counter(blue), Counter(black); shared = set(cb) & set(ck)
    rng = random.Random(7); sh = []
    for _ in range(2000):
        t = list(seq); rng.shuffle(t); sh.append(len(set(t[:len(blue)]) & set(t[len(blue):])))
    out['blue_black'] = {'blue_types': len(cb), 'black_types': len(ck), 'shared_types': len(shared),
                         'shared_types_null_mean': round(float(np.mean(sh)), 1)}
    br = [len(blue)]; rep = {}
    for n in range(2, 7):
        r, c = ngram_repeats(seq, n, br)
        rep[n] = null_compare(seq, lambda s, n=n: ngram_repeats(s, n, br)[0])
        rep[n]['repeated'] = [(' '.join(k), v) for k, v in c.most_common() if v >= 2][:15]
    out['repeats'] = rep
    out['doubles'] = null_compare(seq, doubles)
    out['near_repeats_d2'] = null_compare(seq, lambda s: near_repeats(s, 2))
    out['near_repeats_d5'] = null_compare(seq, lambda s: near_repeats(s, 5))
    rng = random.Random(11); nsym = len(set(seq))
    srcs = {'english': lambda r: english_text(len(seq), r)}
    if len(sys.argv) > 1:
        cz = re.sub('[^a-z]', '', open(sys.argv[1]).read(30_000_000))
        srcs['czech'] = lambda r: czech_text(len(seq), r, cz)
    for name, gen in srcs.items():
        ctrl = defaultdict(list)
        for _ in range(200):
            ct = homophonic(gen(rng), nsym, rng)
            for n in range(2, 5): ctrl[n].append(ngram_repeats(ct, n)[0])
            ctrl['doubles'].append(doubles(ct)); ctrl['near2'].append(near_repeats(ct, 2)); ctrl['near5'].append(near_repeats(ct, 5))
        out[f'{name}_homophonic_controls'] = {str(k): {'mean': round(float(np.mean(v)), 2), 'sd': round(float(np.std(v)), 2)} for k, v in ctrl.items()}
    longest = []
    for n in range(10, 2, -1):
        _, c = ngram_repeats(seq, n, br)
        for k, v in c.items():
            if v >= 2:
                pos = [where[i] for i in range(len(seq) - n + 1) if tuple(seq[i:i + n]) == k]
                longest.append({'n': n, 'gram': ' '.join(k), 'positions': pos})
        if longest: break
    out['longest_repeats'] = longest
    # repeats of length >= 3, all, with positions
    allrep = []
    for n in (5, 4, 3):
        _, c = ngram_repeats(seq, n, br)
        for k, v in c.items():
            if v >= 2:
                allrep.append({'n': n, 'gram': ' '.join(k), 'positions': [where[i] for i in range(len(seq) - n + 1) if tuple(seq[i:i + n]) == k]})
    out['repeats_3plus'] = allrep
    out['counts'] = Counter(seq).most_common()
    json.dump(out, open(HERE + '/results2/stats2.json', 'w'), indent=1)
    for k, v in out.items():
        if k != 'counts': print(k, json.dumps(v)[:700])


if __name__ == '__main__':
    main()
