"""latt_one.py IDX SHIFTS [alpha] [atb]: lattice-decode one transcribed notice (all letters) with a shift set."""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from screen import load_trans, clean
idx = int(sys.argv[1]); sh = sys.argv[2]; al = sys.argv[3] if len(sys.argv) > 3 else '26'; atb = len(sys.argv) > 4
r = load_trans()[idx]; t = clean(r['text'])
print(r['date'], r['sig'], '|', r['text'])
if atb:  # apply atbash first (c -> reversed), then shifts become Caesar on the mirrored letter
    A = 'abcdefghijklmnopqrstuvwxyz' if al == '26' else 'abcdefghijklmnopqrstuvxyz'
    t = ''.join((A[len(A) - 1 - A.index(c.lower())].upper() if c.isupper() else A[len(A) - 1 - A.index(c)]) if c.lower() in A else c for c in t)
    # atbash k - i  == (n-1-i) - (n-1-k): shift by -(n-1-k)
    n = len(A); sh = ','.join(str((-(n - 1 - int(k))) % n) for k in sh.split(','))
out = subprocess.run(['python3', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lattice.py'), '--shifts', sh, '--alpha', al, t], capture_output=True, text=True).stdout
print('=>', out.strip())
