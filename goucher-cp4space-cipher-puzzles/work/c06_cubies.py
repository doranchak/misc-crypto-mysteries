"""Cipher 6 'Puzzling' - hidden image chain and cubie alphabet (the ciphertext itself is solved in c06_cycle.py).

The post shows puzzling.jpg (26 Rubik's-cube pieces) and links followme.jpg.  The WordPress media
library of the post holds more images, found by changing file names as each picture suggests:
  followme.jpg  10 cubies                                   -> FOLLOW WHOM
  leader.jpg    door sign "Prof LEADER", "I live here. Name me."  -> Imre Leader
  imre.jpg      Imre Leader at Othello, "FOLLOW ME...", a sheet "MORE INTRODUCTORY PROBLEMS
                QUESTION 9" and the map z -> i z*  (swaps Re and Im)  -> imre -> reim
  reim.jpg      21 cubies                                   -> MIND YOUR PEAS AND QUEUES  (p -> q)
  quzzling.jpg  23 cubies, colours inverted and order reversed ("Two wrongs don't make a right."),
                plus a Mathematica picture of a space-filling polycube curve
                                                           -> MATHEMATICAL MINDBENDERS (Peter Winkler's book)
The 26 cubies of puzzling.jpg are the complete set of 3x3x3 pieces (8 corners, 12 edges, 6 centres).
Taking them in reading order as A..Z decodes every hidden message above, so this is the alphabet.
The crest on puzzling.jpg is the sinister half of the Gonville & Caius College arms (John Caius).
This script decodes the hidden messages from src/ct/06_hidden.txt and lists the cube position
(x = red, y = white, z = green axis) of every ciphertext letter.  Output: results/06_clues.txt
"""
import os
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
sec, data = None, {}
for line in open(B + '/src/ct/06_hidden.txt'):
    line = line.strip()
    if not line or line.startswith('#'): continue
    if line.startswith('['): sec = line[1:-1]; continue
    data[sec] = line.split()
key = lambda c: ''.join(sorted(c))
alpha = {key(c): A[i] for i, c in enumerate(data['puzzling'])}
assert len(alpha) == 26
UNINV = {'k': 'W', 'u': 'Y', 'y': 'B', 'c': 'R', 'm': 'G', 'l': 'O'}
out = []
for name in ('followme', 'reim', 'quzzling'):
    cubies = data[name]
    if name == 'quzzling':
        cubies = [''.join(UNINV[x] for x in c) for c in cubies][::-1]
    msg = ''.join(alpha[key(c)] for c in cubies)
    print('%-9s %s' % (name, msg)); out.append('%s: %s' % (name, msg))
V = {'W': (0, 1, 0), 'Y': (0, -1, 0), 'G': (0, 0, 1), 'B': (0, 0, -1), 'R': (1, 0, 0), 'O': (-1, 0, 0)}
pos = {}
for i, c in enumerate(data['puzzling']):
    pos[A[i]] = tuple(sum(V[ch][k] for ch in c) for k in range(3))
ct = ''.join(ch for ch in open(B + '/src/ct/06.txt').read() if ch.isalpha())
print('ciphertext (%d letters):' % len(ct), ct)
print('cube positions:', ' '.join('%s%s' % (c, ''.join('-0+'[v + 1] for v in pos[c])) for c in ct[:20]), '...')
open(B + '/results/06_clues.txt', 'w').write(
    'Cipher 6 hidden messages (cubie alphabet = puzzling.jpg reading order):\n' + '\n'.join(out) +
    '\nCiphertext: solved by work/c06_cycle.py (results/06_plain.txt), password vandeventer.\n')
