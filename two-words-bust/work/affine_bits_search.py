"""All 12 strides x 28 offsets x 24 digit maps of the 28-digit core (= every arrangement linking the
MOD-L gallery images), read as 5-, 6- and 7-bit characters at every bit offset, both bit orders.
Pass = only letters/space, and the text (one space allowed, and then it must sit between the words)
is exactly two words from the top-10k list (each >= 2 letters, or A/I).  A real two-word phrase would
show up as two common words; the list of passes is the chance background.  Prints passes only."""
import itertools
import numpy as np
CORE = [int(c) for c in '2320202033333223322102000230']
words = set()
for line in open('work/count_1w_top50k.txt'):
    w = line.split()[0].upper()
    if len(w) >= 3 or w in ('A', 'I'): words.add(w)
    if len(words) >= 10000: break
words = {w for w in words if len(w) >= 2 or w in ('A', 'I')}
rank = {}
for i, line in enumerate(open('work/count_1w_top50k.txt')):
    rank.setdefault(line.split()[0].upper(), i)
ITA2 = {3: 'A', 25: 'B', 14: 'C', 9: 'D', 1: 'E', 13: 'F', 26: 'G', 20: 'H', 6: 'I', 11: 'J', 15: 'K', 18: 'L',
        28: 'M', 12: 'N', 24: 'O', 22: 'P', 23: 'Q', 10: 'R', 5: 'S', 16: 'T', 7: 'U', 30: 'V', 19: 'W', 29: 'X',
        21: 'Y', 17: 'Z', 4: ' '}
def seg(t):
    t = t.strip()
    if t.count(' ') > 1: return None
    if ' ' in t:
        a, b = t.split(' ')
        return [a, b] if a in words and b in words else None
    for i in range(1, len(t)):
        if t[:i] in words and t[i:] in words: return [t[:i], t[i:]]
    return None
seen = set(); tried = 0; passing = []
for st in range(1, 28):
    if np.gcd(st, 28) != 1: continue
    for o in range(28):
        seq = [CORE[(st * j + o) % 28] for j in range(28)]
        for perm in itertools.permutations(range(4)):
            q = tuple(perm[v] for v in seq)
            if q in seen: continue
            seen.add(q)
            for dbit in (0, 1):
                bits = ''.join(format(v, '02b')[::-1] if dbit else format(v, '02b') for v in q)
                for w in (5, 6, 7):
                    for off in range(w):
                        ch = [bits[i:i + w] for i in range(off, 56 - w + 1, w)]
                        for cb in (0, 1):
                            vals = [int(c[::-1] if cb else c, 2) for c in ch]
                            outs = []
                            if w == 5:
                                outs += [''.join(chr(64 + v) if 1 <= v <= 26 else (' ' if v == 0 else '#') for v in vals),
                                         ''.join(chr(65 + v) if v < 26 else (' ' if v == 26 else '#') for v in vals),
                                         ''.join(ITA2.get(v, '#') for v in vals)]
                            elif w == 6:
                                outs += [''.join(chr(32 + v) for v in vals),
                                         ''.join(chr(64 + v) if 1 <= v <= 26 else (' ' if v == 0 else '#') for v in vals)]
                            else:
                                outs += [''.join(chr(v) if 32 <= v < 127 else '#' for v in vals)]
                            for t in outs:
                                tried += 1
                                t = t.upper()
                                if all(c.isalpha() or c == ' ' for c in t):
                                    sg = seg(t)
                                    if sg: passing.append((st, o, perm, dbit, w, off, cb, t, sg))
print('distinct digit streams', len(seen), ' readings tried', tried)
print('passing readings', len(passing))
passing.sort(key=lambda p: max(rank[w] for w in p[-1]))
print('best 15 by the rarer word\'s frequency rank:')
for p in passing[:15]: print(p, [rank[w] for w in p[-1]])
