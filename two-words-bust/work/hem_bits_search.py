"""Read the hem stream (now with a known start and direction) as bit strings of several widths.
Streams: core 28 digits (hem slots 2-29) and full 32 digits; both directions; all 24 digit maps;
2 bits per digit, high bit first or low bit first; char widths 5/6/7/8 at every bit offset;
alphabets: ASCII (7/8-bit), A1Z26 / A0Z25 (5-bit), ITA2 letters (5-bit), DEC SIXBIT (6-bit).
A reading 'passes' if every character is a letter or space and it splits into <= 3 dictionary words.
Prints only counts and passing readings."""
import itertools
FULL = [int(c) for c in '22232020203333322332210200023000']
CORE = FULL[2:30]
words = set()
for line in open('work/count_1w_top50k.txt'):
    w = line.split()[0].upper()
    if len(w) >= 2 or w in ('A', 'I'): words.add(w)
    if len(words) >= 30000: break
ITA2 = {3: 'A', 25: 'B', 14: 'C', 9: 'D', 1: 'E', 13: 'F', 26: 'G', 20: 'H', 6: 'I', 11: 'J', 15: 'K', 18: 'L',
        28: 'M', 12: 'N', 24: 'O', 22: 'P', 23: 'Q', 10: 'R', 5: 'S', 16: 'T', 7: 'U', 30: 'V', 19: 'W', 29: 'X',
        21: 'Y', 17: 'Z', 4: ' '}
def seg(s, maxw=3):
    s = s.replace(' ', '')
    if not s: return None
    best = [None] * (len(s) + 1); best[0] = []
    for i in range(1, len(s) + 1):
        for j in range(max(0, i - 12), i):
            if best[j] is not None and s[j:i] in words and len(best[j]) < maxw:
                cand = best[j] + [s[j:i]]
                if best[i] is None or len(cand) < len(best[i]): best[i] = cand
    return best[-1]
tried = 0; passing = []
for name, D in (('core28', CORE), ('full32', FULL)):
    for rev in (0, 1):
        S = D[::-1] if rev else D
        for perm in itertools.permutations(range(4)):
            q = [perm[v] for v in S]
            for dbit in (0, 1):
                bits = ''.join((format(v, '02b') if dbit == 0 else format(v, '02b')[::-1]) for v in q)
                for w in (5, 6, 7, 8):
                    for off in range(w):
                        chunks = [bits[i:i + w] for i in range(off, len(bits) - w + 1, w)]
                        if len(chunks) < 4: continue
                        for cb in (0, 1):
                            vals = [int(c if cb == 0 else c[::-1], 2) for c in chunks]
                            outs = []
                            if w in (7, 8):
                                outs.append(('ascii', ''.join(chr(v) if 32 <= v < 127 else '\x00' for v in vals)))
                            if w == 5:
                                outs.append(('a1z26', ''.join(chr(64 + v) if 1 <= v <= 26 else (' ' if v == 0 else '\x00') for v in vals)))
                                outs.append(('a0z25', ''.join(chr(65 + v) if v < 26 else '\x00' for v in vals)))
                                outs.append(('ita2', ''.join(ITA2.get(v, '\x00') for v in vals)))
                            if w == 6:
                                outs.append(('sixbit', ''.join(chr(32 + v) for v in vals)))
                                outs.append(('a1z26', ''.join(chr(64 + v) if 1 <= v <= 26 else (' ' if v == 0 else '\x00') for v in vals)))
                            for enc, txt in outs:
                                tried += 1
                                t = txt.upper()
                                if all(ch.isalpha() or ch == ' ' for ch in t) and '\x00' not in t:
                                    sg = seg(t)
                                    if sg: passing.append((name, rev, perm, dbit, w, off, cb, enc, t, sg))
print('readings tried', tried)
print('all letters/space AND splits into <=3 dictionary words:', len(passing))
for p in passing: print(p)
