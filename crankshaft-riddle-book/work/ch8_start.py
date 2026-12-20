# Where does the period-6 structure start inside chapter 8?  usage: python -I ch8_start.py spans.json
# (spans.json = output of extract_spans.py on src/Riddle.pdf)
import sys, json
import numpy as np
S = json.load(open(sys.argv[1]))
txt = ''.join(s['text'] + '\n' for s in S if s.get('size') == 11.0 and s.get('font') == 'TimesNewRomanPSMT' and 158 <= s['page'] <= 185)
L = np.array([ord(c.lower()) - 97 for c in txt if c.isascii() and c.isalpha()])
print("chapter 8 letters:", len(L))
for a in range(0, len(L), 1500):
    seg = L[a:a + 1500]
    print(f"letters {a:5d}-{a+len(seg)-1:5d}: lag-6 coincidence x26 = {26*np.mean(seg[6:] == seg[:-6]):5.2f}")
# exact start: first index s such that the 6-letter-periodic agreement holds from s on
key = np.array([0, 4, 7, 8, 22, 4])
for s in range(7200, 7290):
    v = (L[s:s + 24] - key[np.arange(24) % 6]) % 26
    smooth = np.mean(np.minimum(np.abs(np.diff(v)), 26 - np.abs(np.diff(v))))
    if smooth < 1.5:
        print("first start index with smooth key-removed values:", s, "mean step", round(float(smooth), 2)); break
print("image letters = len - start =", len(L) - s, "= 150 x 150" if len(L) - s == 22500 else "")
