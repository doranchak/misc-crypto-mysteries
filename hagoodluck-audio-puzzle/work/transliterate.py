# Map glyph classes to standard-Pigpen letters (image in BMP bottom-up-corrected orientation) and print lines
import sys, json
from collections import Counter
d = json.load(open(sys.argv[1]))
# class id -> standard pigpen letter (shape description in comment)
STD = {19:'A',  # _| right+bottom
       6:'J',   # _| dot
       17:'K',  # |_| dot   (plain |_| = B does not occur)
       3:'C', 16:'L',     # |_   and dotted
       21:'D', 1:'M',     # ]    and dotted
       14:'E',            # box  (dotted box = N does not occur)
       20:'F', 22:'O',    # [
       8:'G', 18:'P',     # -|  (top+right)
       5:'H', 4:'Q',      # top+left+right
       11:'I', 2:'R',     # top+left
       10:'S', 0:'W',     # V
       7:'T', 12:'X',     # >
       9:'U', 15:'Y',     # <
       23:'V', 13:'Z'}    # ^
lines = []
for L in d['lines']:
    s = ''.join(STD[c] if c is not None else ' ' for c in L['cells'])
    lines.append(s)
    print(s)
cnt = Counter(ch for s in lines for ch in s if ch != ' ')
print(cnt.most_common())
open(sys.argv[2], 'w').write('\n'.join(lines) + '\n')
