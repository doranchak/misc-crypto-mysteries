"""Anagram check for the two short scrambles: 'Itrsiv iecntvai' (r/illuminati title) and 'Hhel deZegtehpl netnuni' (Beckoning).
Word list: top-50k English words (count_1w, from ../../askreddit-secrets-imgur-code/work/) + a small Latin list.
Run: /opt/homebrew/bin/python3.11 short_anagrams.py   (~3 min)"""
import collections, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
def find_up(rel):
    d = HERE
    for _ in range(4):
        p = os.path.join(d, rel)
        if os.path.exists(p): return p
        d = os.path.dirname(d)
WL = find_up('askreddit-secrets-imgur-code/work/count_1w_top50k.txt')
words = []
for line in open(WL):
    w = line.split()[0].lower()
    if w.isalpha() and (len(w) > 1 or w in ('a', 'i')): words.append(w)
LATIN = ('veritas vincit invicti invicta invictus vici vidi veni scientia potentia est et in vis vir virtus vita via nostra ignorantia '
         'quaere caritas deus pater mater lux veritatis scientiae vitae nihil omnia amor tempus ars ratio civitas vincere victor victrix victa '
         'victi vinci vivit vivat initium tristis aeternus aeterna').split()
C = collections.Counter
def anagrams(target, nwords, top):
    T = C(target.lower().replace(' ', ''))
    vocab = set(words[:top]) | set(LATIN)
    rank = {w: i for i, w in enumerate(words)}
    cand = sorted(w for w in vocab if not (C(w) - T))
    res = set()
    def rec(rem, chosen, depth):
        if not rem: res.add(tuple(chosen)); return
        if depth == 0: return
        for w in cand:
            if chosen and w < chosen[-1]: continue
            cw = C(w)
            if not (cw - rem): rec(rem - cw, chosen + [w], depth - 1)
    rec(T, [], nwords)
    return sorted(res, key=lambda t: sum(rank.get(w, 600) for w in t))
out = []
for label, text, n, top in (('Itrsiv iecntvai, 2 words', 'Itrsiv iecntvai', 2, 50000),
                            ('Beckoning, 3 words (all 21 letters incl. Z)', 'Hhel deZegtehpl netnuni', 3, 50000),
                            ('Beckoning, 3 words, Z left out', 'Hhel degtehpl netnuni', 3, 40000)):
    r = anagrams(text, n, top)
    out.append('%s: %d solutions' % (label, len(r)))
    out += ['   ' + ' '.join(t) for t in r[:15]]
    print('\n'.join(out[-1 - min(15, len(r)):]), flush=True)
open(os.path.join(HERE, '../results/short_anagrams.txt'), 'w').write('\n'.join(out) + '\n')
