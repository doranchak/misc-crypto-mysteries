"""The key, recovered by reading the photo (see ../index.html).

A glyph = one written syllable block, read  first consonant + second consonant + vowel.
  vowel        : the two big marks in the left column (top, bottom)
  1st consonant: the small marks in the upper right quarter      (TR code)
  2nd consonant: the small marks in the lower right quarter      (BR code)
Codes are the transcription letters used in trans.txt (legend in build_report.py).
"""
# (top-left mark, bottom-left mark) -> vowel;  ('-', 'x') = no vowel
VOWEL = {('0', '0'): 'a', ('0', '1'): 'e', ('1', '0'): 'i', ('0', '-'): 'o', ('-', '0'): 'u', ('-', 'x'): ''}
# upper-right forms -> first consonant ('A' = "x over -" = none; '?' = an ink blot, read r from context)
TR = {'A': '', 'B': 'k', 'C': 'n', 'D': 'r', 'E': 'p', 'F': 'm', 'G': 't', 'H': 'l', 'I': 'g',
      'J': 'w', 'K': 'f', 'L': 'd', 'M': 's', 'N': 'v', '?': 'r'}
# lower-right forms -> second consonant ('a' = "x over 0" = none; 'c' seen once, letter unknown)
BR = {'a': '', 'b': 'h', 'c': '?', 'd': 'g', 'e': 'd', 'f': 'p', 'g': 'l', 'h': 's', 'i': 'r',
      'j': 't', 'k': 'w', 'X': 'b'}
