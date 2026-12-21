import sys, re
sys.path.insert(0, sys.argv[1])
from morse import MORSE
t = open(sys.argv[2]).read()
L = [l for l in t.split('\n') if l.startswith('    ') and l.strip()][2].strip()
gaps = re.findall(r'[A-Za-z]+([^A-Za-z]*)', L)
print([g for g in gaps])
# rule: ',' = letter break, '.' = word break, then the run of spaces after = element (1 space dot, 2 spaces dash)
out = ''; cur = ''
for g in gaps:
    punct = g.strip(' ')
    spaces = len(g) - len(punct)
    if punct == ',':
        out += MORSE.get(cur, '#'); cur = ''
    elif punct == '.':
        out += MORSE.get(cur, '#') + ' '; cur = ''
    if spaces == 1: cur += '.'
    elif spaces == 2: cur += '-'
print(out, '| leftover', cur)
