# write numeric cipher files (ASCII code of each transcription char) for azsolve, in reading order
import os, sys
H = os.path.dirname(os.path.abspath(__file__))
rd = lambda p: ''.join(open(p).read().split())
V = {'v1': rd(os.path.join(H, '../results/old_ascii_from_page_2023.txt')),
     'v2': rd(os.path.join(H, '../results/current_ascii_from_page.txt'))}
out = sys.argv[1]
for k, c in V.items():
    for lab, s in (('fwd', c), ('rev', c[::-1])):
        open(os.path.join(out, '%s_%s.txt' % (k, lab)), 'w').write(' '.join(str(ord(ch)) for ch in s) + '\n')
