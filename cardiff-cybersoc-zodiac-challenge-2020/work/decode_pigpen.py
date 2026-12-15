# Decode Challenge 1 with the standard Pigpen key.
import sys, json
gl = json.load(open(sys.argv[1]))
# shape class -> (plain letter, dotted letter)
CLS = {9:('A','J'), 11:('B','K'), 8:('C','L'), 10:('D','M'), 6:('E','N'), 7:('F','O'),
       5:('G','P'), 1:('H','Q'), 2:('I','R'), 3:('S','W'), 0:('T','X'), 4:('U','Y'), 12:('V','Z')}
lines = {}
for g in gl:
    ch = CLS[g['cls']][1 if g['dot'] else 0]
    sep = ' ' if (g['gap_before'] or 0) > 12 else ''
    lines.setdefault(g['line'], []).append(sep + ch)
txt = [''.join(v) for k, v in sorted(lines.items())]
for t in txt: print(t)
open(sys.argv[2], 'w').write('\n'.join(txt) + '\n')
