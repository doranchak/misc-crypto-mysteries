"""Controls for the fake-word-list explanation of r/Decoders umg3a1.

1. Chance hits: generate English-like pseudo-words with character Markov models
   (order 2 and 3, trained on the top-50k Norvig words) at the token lengths seen
   in the post and count how many happen to be entries of the 2022 fake-word list.
2. Chance segmentation: how often does a random 6-letter Markov string split into
   list entries the way KIRUBA splits into KI+RU+BA?
3. Shared-source check: other Reddit users' made-up words (the only two other
   archived Reddit hits for DIFFETRUCTION / PATROTTENONDAL) against the same list.
4. Letter statistics of the 90-letter text.

Run from work/:  python3 -I controls.py   (writes ../results/controls.txt)
"""
import json
import math
import os
import random
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
OUT = os.path.join(HERE, '..', 'results')
random.seed(20221510)

TEXT = 'PITHSTS ADLIARVERTIANG BOXTONY PATROTTENONDAL DIFFETRUCTION MOHANNELES ECH NESSESSEKIRUBAHEJELINK'
TOKENS_IN_LIST = ['PITHSTS', 'ADLIARVERTIANG', 'BOXTONY', 'PATROTTENONDAL', 'DIFFETRUCTION',
                  'MOHANNELES', 'ECH', 'NESSESSE', 'HEJELINK']


def load_list(fn):
    d = json.load(open(os.path.join(DATA, fn)))
    d = d.get('data', d) if isinstance(d, dict) else d
    return [(x['word'] if isinstance(x, dict) else x).upper() for x in d]


def load_english(n=50000):
    words = []
    for i, line in enumerate(open(os.path.join(DATA, 'count_1w_top50k.txt'))):
        w, c = line.split()
        if w.isalpha():
            words.append((w.upper(), int(c)))
        if i >= n:
            break
    return words


class Markov:
    def __init__(self, words, order):
        self.k = order
        self.t = defaultdict(Counter)
        for w, c in words:
            s = '^' * order + w + '$'
            wt = max(1, int(math.log10(c)))  # mild frequency weighting
            for i in range(order, len(s)):
                self.t[s[i - order:i]][s[i]] += wt

    def gen(self, length, tries=200):
        """Generate a pseudo-word of exactly `length` letters (rejection sampling)."""
        for _ in range(tries):
            ctx = '^' * self.k
            out = ''
            while True:
                c = self.t[ctx]
                if not c:
                    break
                ch = random.choices(list(c), weights=list(c.values()))[0]
                if ch == '$':
                    break
                out += ch
                ctx = (ctx + ch)[-self.k:]
                if len(out) > length:
                    break
            if len(out) == length:
                return out
        return None


def segmentable(s, idx):
    ok = [False] * (len(s) + 1)
    ok[0] = True
    for i in range(len(s)):
        if ok[i]:
            for j in range(i + 1, len(s) + 1):
                if s[i:j] in idx:
                    ok[j] = True
    return ok[-1]


def main():
    os.makedirs(OUT, exist_ok=True)
    L = load_list('fake-words-wayback-20220527001547.json')
    S = set(L)
    eng = load_english()
    E = {w for w, _ in eng}
    lines = []
    p = lines.append

    p(f'Fake-word list (Wayback 2022-05-27): {len(L)} entries; '
      f'length histogram {sorted(Counter(map(len, L)).items())}')
    p(f'Entries that are also among the top-50k English words: {sum(w in E for w in L)}')
    p('')

    # 1. chance hits for English-like pseudo-words
    lengths = [len(t) for t in TOKENS_IN_LIST]
    for order in (2, 3):
        M = Markov(eng, order)
        n = 0
        hits = 0
        hits_by_len = Counter()
        per_len = 5000
        for ln in sorted(set(lengths)):
            k = 0
            while k < per_len:
                w = M.gen(ln)
                if w is None or w in E:
                    continue
                k += 1
                n += 1
                if w in S:
                    hits += 1
                    hits_by_len[ln] += 1
        rate = hits / n
        p(f'[1] order-{order} Markov pseudo-words (not real words), {per_len} per length '
          f'{sorted(set(lengths))}: {hits}/{n} are list entries (rate {rate:.2e}); '
          f'by length {dict(sorted(hits_by_len.items()))}')
        # probability that all 9 tokens (same lengths) are entries by chance
        lp = 0.0
        for ln in lengths:
            r = (hits_by_len[ln] + 1) / (per_len + 2)  # add-one upper-ish estimate
            lp += math.log10(r)
        p(f'    => chance that 9 independent pseudo-words of these lengths are ALL entries '
          f'<= 10^{lp:.1f} (add-one estimate per length)')
    p('')

    # 2. chance segmentation of a 6-letter string into list entries
    M = Markov(eng, 2)
    n = seg = seg2 = 0
    two = {w for w in L if len(w) == 2}
    while n < 20000:
        w = M.gen(6)
        if w is None:
            continue
        n += 1
        if segmentable(w, S):
            seg += 1
        if all(w[i:i + 2] in two for i in (0, 2, 4)):
            seg2 += 1
    p(f'[2] {len(two)} two-letter entries. Random 6-letter order-2 Markov strings that split '
      f'into list entries: {seg}/{n} ({seg / n:.1%}); into three 2-letter entries: '
      f'{seg2}/{n} ({seg2 / n:.1%}).  KIRUBA = KI+RU+BA')
    uni = Counter()
    for a in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
        for b in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
            uni[a + b in two] += 1
    p(f'    share of all 676 letter pairs that are entries: {uni[True] / 676:.1%}')
    p('')

    # 3. shared-source check: other Reddit users' invented words
    others = {
        'u/stardustjihadist r/VXJunkies k5a43gb (2023-10-17)':
            ['patrottenondal', 'aerogravy', 'diflay', 'volvencritic', 'ankelers', 'sploop', 'gaque'],
        'u/HotPhilly r/PicturesOfThingss titles Oct 2022-Feb 2023 (single invented words)':
            'endency dissorial obvia remoge prompter suririryiecldi linguetta rivas minulle gozi '
            'coredoom bistup evdal immpreator chamenthropha cryptonauseam voquev diffetruction '
            'abducter dachlush summosomed membles catockle confirement wormnado pintifica horizent '
            'scanous onfusioned unuvursul vaptic grenen blust brekash biratch lowvil scanncan '
            'seafoamed disceath halizars skepordless'.split(),
    }
    for who, ws in others.items():
        inl = [w for w in ws if w.upper() in S]
        p(f'[3] {who}: {len(inl)}/{len(ws)} in the list: {", ".join(inl)}')
    p('')

    # 4. letter statistics
    t = TEXT.replace(' ', '')
    c = Counter(t)
    ic = sum(v * (v - 1) for v in c.values()) / (len(t) * (len(t) - 1))
    p(f'[4] {len(t)} letters, {len(set(t))} distinct, IC {ic:.4f} (English ~0.066, random 0.038); '
      f'top letters {"".join(k for k, _ in c.most_common(10))}')
    open(os.path.join(OUT, 'controls.txt'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
