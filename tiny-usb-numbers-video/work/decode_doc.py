import json, sys
sys.path.insert(0, 'work')
from ocr_lib import parse
from chain import *
d = json.load(open(sys.argv[1]))
pages = [[]]
for l in d['lines']:
    if l['text'] == 'SEP': pages.append([])
    else: pages[-1].append(parse(l['text']))
print('pages', len(pages), [len(p) for p in pages], [sum(len(x) for x in p) for p in pages])
allnums = [n for p in pages for line in p for n in line]
print('total numbers', len(allnums))
ph, rest, bad, amb = best_b64(letters(allnums))
print('b64 phase', ph, 'bad blocks', len(bad), bad[:20], 'ambiguous', len(amb))
L3 = b64_lenient(rest)
L4 = bin_to_chars(L3)
print('L4 length', len(L4))
# find scheme switch: first letter in L4
import re
m = re.search(r'[A-Za-z]', L4); print('first letter in L4 at', m.start() if m else None, 'of', len(L4))
json.dump(dict(nums=allnums, pages=[[n for line in p for n in line] for p in pages], L3=L3, L4=L4), open(sys.argv[2], 'w'))
