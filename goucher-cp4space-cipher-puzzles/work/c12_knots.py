"""Cipher 12 (Knot homophonic): 12x11 grid of Mathematica KnotData tube renderings.

Method
1. Cut src/cp4space/full/12_knotcipher.png (960x880) into 132 tiles (80 px grid) and cluster
   pixel-identical tiles: 49 distinct images.
2. Plain circles (three colours: clusters 4, 10, 20) are the unknot = word space.
3. "Knot homophonic": knot/not are homophones. The cipher is homophonic only if you treat the
   different colourings/orientations as different symbols; by topology it is a simple
   substitution (the Perko-pair remark: two pictures can be the same knot). Visually certain
   merges: 7_1 seven-point stars (18, 31, 40), 5_1 five-point stars (23, 33, 47), trefoils (35, 36),
   figure-eight 4_1 (5, 42).
4. Solve the remaining symbols as a homophonic substitution with the word breaks. It was cracked
   with an AZdecrypt-style homophonic annealer and spaced 5-grams (every restart reached the
   same key): azsolve27.c from (unresolved)/gilvasunner-cipher/work with AZdecrypt's
   5-grams_english+spaces table, 32 restarts, cluster ids as symbols, -fixsym 4=_ (all spaces merged
   to 4). A plain quadgram hill-climb without word breaks was tried and fails (degenerate THE/THAT
   output), so the script applies the recorded key.
Plaintext: WELL DONE FOR SOLVING THE KNOT CIPHER IN ORDER TO ENTER THE SECRET AREA YOULL NEED
THE PASSWORD WHICH IS HORTON MANY CONGRATULATIONS  -> password horton (oracle OK).
Usage: python3 c12_knots.py
"""
import os
import numpy as np
from PIL import Image
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
im = np.asarray(Image.open(B + '/src/cp4space/full/12_knotcipher.png').convert('RGB')).astype(int)
tiles = [im[r*80+1:r*80+79, c*80+1:c*80+79] for r in range(11) for c in range(12)]
lab = [-1]*len(tiles); reps = []
for i, t in enumerate(tiles):
    for k, j in enumerate(reps):
        if np.abs(t - tiles[j]).mean() < 0.5: lab[i] = k; break
    else:
        lab[i] = len(reps); reps.append(i)
print('distinct tile images:', len(reps))
SPACE = {4, 10, 20}
MERGE = {31: 18, 40: 18, 33: 23, 47: 23, 36: 35, 42: 5}   # same knot type, different colour/orientation
seq = ['_' if x in SPACE else MERGE.get(x, x) for x in lab]
print('symbols:', ' '.join(str(s) for s in seq))
KEY = {0:'W',1:'E',2:'L',3:'L',5:'D',6:'O',7:'N',8:'F',9:'R',11:'S',12:'O',13:'V',14:'I',15:'N',16:'G',
       17:'T',18:'H',19:'E',21:'K',22:'N',23:'C',24:'P',25:'E',26:'R',27:'I',28:'O',29:'T',30:'T',32:'S',
       34:'R',35:'A',37:'Y',38:'U',39:'L',41:'P',43:'W',44:'I',45:'M',46:'Y',48:'G'}
plain = ''.join(' ' if s == '_' else KEY[s] for s in seq)
print(plain)
open(B + '/results/12_plain.txt', 'w').write(plain + '\n')
