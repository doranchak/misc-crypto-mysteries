"""Cipher 34 (Manual): a book cipher on the King James Bible.

Header 'NBSI 3.3253.3449.77369': the dots are multiplication signs and NBSI is ISBN reversed.
3*3253*3449*77369 = 2604147000879, reversed 9780007414062 = ISBN of Collins' 'King James
Bible: 400th Anniversary Edition' (2011): the 'four hundred year old book'.
Each reference c:v.w is Genesis chapter c, verse v, word w (src/ref/kjv_genesis.txt,
Gutenberg KJV text).  The words read: WELL DONE FOR BREAKING THIS. THE PASS WORD IS BDELLIUM.
THIS REQUIRED KNOWLEDGE OF A FOUR HUNDRED YEAR OLD BOOK. - ADAM (Gen 2:20 word 2).
"""
import os, re
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
p = 3 * 3253 * 3449 * 77369
isbn = str(p)[::-1]
gen = open(B + '/src/ref/kjv_genesis.txt', encoding='utf-8').read()
verses = {}
for m in re.finditer(r'(\d+):(\d+) (.*?)(?=\n\s*\n|\s\d+:\d+ |\Z)', gen, re.S):
    verses[(int(m.group(1)), int(m.group(2)))] = ' '.join(m.group(3).split())
refs = [r for l in open(B + '/src/ct/34.txt') if not l.startswith('#') for r in l.split() if ':' in r]
words = []
for r in refs:
    c, v, w = map(int, re.split('[:.]', r))
    words.append(re.findall(r"[A-Za-z']+", verses[(c, v)])[w - 1])
out = f'3*3253*3449*77369 = {p} -> reversed ISBN {isbn}\n' + ' '.join(words) + '\n'
print(out)
open(B + '/results/34_plain.txt', 'w').write(out)
