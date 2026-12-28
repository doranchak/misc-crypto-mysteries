"""Cipher 51 'Wild bee chase' - steps 1-3 solved, final image lost.

Step 1  The ten signs on the left of animal.png are Linear B syllabograms:
        row 1  wi-ki-pe-di-a  = WIKIPEDIA,   row 2  ki-ne-to-so-me = KINETOSOME.
        The fly equation f(lambda x + mu y) = lambda f(x) + mu f(y) says the fly is "linear":
        a Linear B(ee) - the title's wild bee.
Step 2  Wikipedia "Kinetosome" redirects to "Basal body".  Its lead paragraph as of January 2014
        (revision 548045903, src/ref/51_basal_body_rev548045903.txt) is indexed by the
        Mathematica-style list {{word, letter}, ...} under the equation.
Step 3  The pairs spell REVERSE FILENAME.  The file is animal.png, so the next step is
        lamina.png.  That file is not on cp4space.hatsya.com (2014/01 and 2020/09 give 404),
        not on cp4space.files.wordpress.com, and not in the Wayback Machine (the 2014/01
        uploads folder has captures of other files only), so the chase stops here.
Output: results/51_steps.txt
"""
import os, re
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
SYL = {'wi': 'WI', 'ki': 'KI', 'pe': 'PE', 'di': 'DI', 'a': 'A', 'ne': 'NE', 'to': 'TO', 'so': 'SO', 'me': 'ME'}
rows = [['wi', 'ki', 'pe', 'di', 'a'], ['ki', 'ne', 'to', 'so', 'me']]   # read by eye from the image
words = [''.join(SYL[s] for s in r) for r in rows]
print('Linear B:', ' '.join(words))
text = [l for l in open(B + '/src/ref/51_basal_body_rev548045903.txt') if not l.startswith('#')][0]
W = re.findall(r"[A-Za-z]+", text)
pairs = [(44, 3), (44, 2), (44, 4), (44, 5), (44, 3), (44, 6), (44, 2),
         (49, 1), (5, 2), (13, 1), (13, 4), (9, 2), (9, 1), (8, 9), (11, 4)]
out = ''.join(W[w - 1][l - 1] for w, l in pairs).upper()
print('pairs ->', out, '  (word 44 = %r)' % W[43])
fn = 'animal'
print('reverse of', fn + '.png', '->', fn[::-1] + '.png')
open(B + '/results/51_steps.txt', 'w').write(
    'Cipher 51 steps:\n1. Linear B: %s\n2. Wikipedia "Kinetosome" -> "Basal body" (rev 548045903), word/letter pairs -> %s\n'
    '3. animal.png reversed -> %s.png (not found online; password not reached)\n' % (' '.join(words), out, fn[::-1]))
