"""Cipher 66 'Hash inversion' (2014-04-21).

The post gives only the MD5 hash 15fbaa066a407be6ca5d86838b756d3d and says it is
'deliberately difficult'. The password is an MD5 pre-image. Brute force over
lower-case strings of length 1-7 (work/md5brute.c) found nothing because the word
has 12 letters. A public reverse-MD5 dictionary (md5.gromweb.com) returns the
12-letter dictionary word 'trisectrices' (plural of trisectrix, a curve used to
trisect angles - a fitting word for Goucher). This script just verifies the hash.
"""
import hashlib, os, re

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
post = open(os.path.join(B, 'src/puzzles/66.txt')).read()
target = re.search(r'\b[0-9a-f]{32}\b', post).group(0)
cand = 'trisectrices'
h = hashlib.md5(cand.encode()).hexdigest()
print('target   ', target)
print('md5(%s) = %s' % (cand, h))
print('match' if h == target else 'NO MATCH')
open(os.path.join(B, 'results/66_plain.txt'), 'w').write(
    'MD5 pre-image of %s:\n%s\n' % (target, cand))
