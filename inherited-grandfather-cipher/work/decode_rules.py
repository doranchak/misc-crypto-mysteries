"""Decode the 'Inherited Cipher' (r/codes 1mk7uq8) with the reconstructed rules.
Line 1 = source letters, line 2 = instruction letters (same length, 158).
Rings: consonants BCDFGHJKLMNPQRSTVWXYZ (21, Y is a consonant), vowels AEIOU (5).
  same group  -> plaintext = midpoint of the two letters on their ring (p = (c+k)/2 mod n)
  other group -> plaintext = source letter moved forward by the instruction letter's
                 position in the ordinary alphabet (A=1 ... Z=26) on the source letter's ring
"""
import sys
CONS='BCDFGHJKLMNPQRSTVWXYZ'; VOW='AEIOU'
def ring(ch): return CONS if ch in CONS else VOW
def dec_pair(c,k):
    r=ring(c); n=len(r); ci=r.index(c)
    if ring(k) is r:
        inv2=(n+1)//2          # inverse of 2 mod odd n
        return r[((ci+r.index(k))*inv2)%n], 'mid'
    return r[(ci+ord(k)-64)%n], 'shift'
def decode(l1,l2):
    return [dec_pair(c,k) for c,k in zip(l1,l2)]
if __name__=='__main__':
    L=open(sys.argv[1]).read().split()
    out=decode(L[0],L[1])
    print(''.join(p for p,_ in out))
