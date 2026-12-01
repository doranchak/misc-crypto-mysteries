import sys
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/sleepingmonads-kryptos-inspired-puzzle')
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/sleepingmonads-kryptos-inspired-puzzle/work')
from data import *
from col import col_decrypt
from playfair import square, pf_dec
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
P1 = ''.join(A[25 - A.index(x)] for x in CHUNKS[0])[::-1]
P4 = ''.join(CHUNKS[3][(26 * i) % 355] for i in range(355))
P5 = col_decrypt(CHUNKS[4], [2, 5, 3, 7, 4, 6, 0, 1])
PG = pf_dec(GRAND, square('PARADOX'))
