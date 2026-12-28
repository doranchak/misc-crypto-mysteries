"""Cipher 14 (Remorse): Morse code (on/off keying) XORed with the Thue-Morse sequence.

The ciphertext is a binary stream over {A, 2}. The hints all point to the Thue-Morse sequence t(n) = popcount(n) mod 2:
the axle picture (Axel Thue), the background grey levels popcount(row)+popcount(column), '2A' (sounds like 'Thue'),
and the title 'Re-morse'. Set bit i = (symbol == '2') XOR t(i). The result is standard Morse keying: 1-runs of length
1/3 = dot/dash, 0-runs of length 1/3/7 = gap inside a letter / between letters / between words.
"""
import os, itertools

B = os.path.dirname(os.path.abspath(__file__)) + '/..'
MORSE = {'.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E', '..-.': 'F', '--.': 'G', '....': 'H', '..': 'I',
         '.---': 'J', '-.-': 'K', '.-..': 'L', '--': 'M', '-.': 'N', '---': 'O', '.--.': 'P', '--.-': 'Q', '.-.': 'R',
         '...': 'S', '-': 'T', '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X', '-.--': 'Y', '--..': 'Z',
         '.-.-.-': '.', '--..--': ',', '-....-': '-', '..--..': '?'}
s = ''.join(open(B + '/src/ct/14.txt').read().split())
bits = [(c == '2') ^ (bin(i).count('1') & 1) for i, c in enumerate(s)]
out, cur = '', ''
for k, g in itertools.groupby(bits):
    n = len(list(g))
    if k: cur += '.' if n == 1 else '-'
    else:
        if n >= 3: out += MORSE.get(cur, '[' + cur + ']'); cur = ''
        if n >= 7: out += ' '
out += MORSE.get(cur, '[' + cur + ']')
print(out)
open(B + '/results/14_plain.txt', 'w').write(out + '\n')
