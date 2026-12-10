"""English quadgram scorer (mean log10 prob per quadgram).
Counts: https://raw.githubusercontent.com/jameslyons/python_cryptanalysis/master/quadgrams.txt
(not committed; downloaded to $QUADGRAMS or ~/.cache/quadgrams.txt on first use)."""
import math, os, urllib.request
URL = "https://raw.githubusercontent.com/jameslyons/python_cryptanalysis/master/quadgrams.txt"
PATH = os.environ.get("QUADGRAMS", os.path.expanduser("~/.cache/quadgrams.txt"))
if not os.path.exists(PATH):
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    urllib.request.urlretrieve(URL, PATH)
_Q = {}
_tot = 0
for line in open(PATH):
    k, v = line.split(); _Q[k] = int(v); _tot += int(v)
for k in _Q: _Q[k] = math.log10(_Q[k] / _tot)
_FLOOR = math.log10(0.01 / _tot)
def score(t):
    t = "".join(c for c in t if c.isalpha())
    if len(t) < 4: return -99
    return sum(_Q.get(t[i:i+4], _FLOOR) for i in range(len(t) - 3)) / (len(t) - 3)
