"""Encoder/decoder for the 'Inherited Cipher' (r/codes 1mk7uq8, u/Falconloft's grandfather).
Two rings: consonants BCDFGHJKLMNPQRSTVWXYZ (21, Y counts as a consonant) and vowels AEIOU (5).
Each plaintext letter is written as a pair (source letter s in line 1, instruction letter k in line 2):
  * s and k in the same ring  -> plaintext = the midpoint of s and k on that ring, p = (s+k)/2 mod n
    (go the way round where the distance is even; e.g. M,X -> F)
  * s and k in different rings -> plaintext = s moved forward on its own ring by k's place in the
    ordinary alphabet (A=1, E=5, I=9, O=15, U=21; B=2 ... Z=26), e.g. B,E -> H; E,D -> A
The plaintext letter is always in the same ring as the source letter.
Encoding is homophonic: the grandfather never reused a (source, instruction) pair; encode() below picks,
for each plaintext letter, the next unused pair, walking source letters upward through the ring and,
for each source letter, the valid instruction letters in alphabetical order (an approximation of the
observed habit, not a claim about his exact order).
"""
CONS = 'BCDFGHJKLMNPQRSTVWXYZ'
VOW = 'AEIOU'
ALPHA = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

def ring(ch):
    return CONS if ch in CONS else VOW

def dec_pair(s, k):
    r = ring(s); n = len(r); si = r.index(s)
    if ring(k) is r:
        return r[((si + r.index(k)) * ((n + 1) // 2)) % n], 'mid'
    return r[(si + ALPHA.index(k) + 1) % n], 'shift'

def decode(line1, line2):
    return ''.join(dec_pair(s, k)[0] for s, k in zip(line1, line2))

def pairs_for(p):
    r = ring(p)
    return [(s, k) for s in r for k in ALPHA if dec_pair(s, k)[0] == p]

def encode(plain, start=0):
    plain = ''.join(ch for ch in plain.upper() if ch in ALPHA)
    used, ptr, l1, l2 = set(), {}, [], []
    for p in plain:
        lst = pairs_for(p)
        i = ptr.get(p, start % len(lst))
        for _ in range(len(lst)):
            if lst[i % len(lst)] not in used:
                break
            i += 1
        s, k = lst[i % len(lst)]
        used.add((s, k)); ptr[p] = (i + 1) % len(lst)
        l1.append(s); l2.append(k)
    return ''.join(l1), ''.join(l2)

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == 'enc':
        a, b = encode(' '.join(sys.argv[2:])); print(a); print(b)
    else:
        a, b = open(sys.argv[1]).read().split()[:2]; print(decode(a, b))
