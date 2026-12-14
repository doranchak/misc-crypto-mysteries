"""Side result: the 1898-99 colon-format number notices. Rule found: the heading number h is the
number for 'a' (a=h, b=h+1, ... wrapping mod 26), i.e. letter = alphabet[(n - h) mod 26]."""
import re, sys
sys.path.insert(0, '.')
from colon_series_probe import NOT
A = 'abcdefghijklmnopqrstuvwxyz'
for k, t in NOT.items():
    h = int(k.split('-')[1])
    out = re.sub(r'\d+', lambda m: A[(int(m.group()) - h) % 26], t)
    print(f'{k}  (a={h})')
    print('   ', t)
    print('   ', re.sub(r'(?<=[a-z]) (?=[a-z])', '', out))
