"""German / English / other n-gram models from the Colossus tables (A-Z, umlauts folded)."""
import math, os

NG = '/Users/doranchak/projects/github/colossus/ngram_data'
_cache = {}


def load(lang, n, spaces=False):
    key = (lang, n, spaces)
    if key in _cache:
        return _cache[key]
    names = {1: 'monograms', 2: 'bigrams', 3: 'trigrams', 4: 'quadgrams', 5: 'quintgrams'}
    fn = os.path.join(NG, lang, '%s_%s%s.txt' % (lang, 'spaces_' if spaces else '', names[n]))
    d = {}
    tot = 0
    for ln in open(fn, encoding='utf-8', errors='replace'):
        p = ln.rstrip('\n').rsplit(' ', 1)
        if len(p) != 2:
            # spaces tables may use '_' or leading space; try tab
            p = ln.rstrip('\n').rsplit('\t', 1)
            if len(p) != 2:
                continue
        g, c = p
        g = g.replace('_', ' ')
        try:
            c = int(c)
        except ValueError:
            continue
        if len(g) != n:
            continue
        d[g.lower()] = c
        tot += c
    lp = {g: math.log10(c / tot) for g, c in d.items()}
    floor = math.log10(0.01 / tot)
    _cache[key] = (lp, floor)
    return lp, floor


def score(s, lang='german', n=4):
    lp, fl = load(lang, n)
    return sum(lp.get(s[i:i + n], fl) for i in range(len(s) - n + 1))
