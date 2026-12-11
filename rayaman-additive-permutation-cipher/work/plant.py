"""Encrypt a test plaintext with rayaman's method: ASCII + random permutation of 1..n, hex."""
import random, sys
pt = sys.argv[1]; random.seed(int(sys.argv[2]))
k = list(range(1, len(pt) + 1)); random.shuffle(k)
print(''.join('%02X' % (ord(ch) + kk) for ch, kk in zip(pt, k)))
