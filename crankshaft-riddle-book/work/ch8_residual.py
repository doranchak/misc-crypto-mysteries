# Residual after removing the period-6 waveform W (Vigenere-style key "aieilm") from chapter-8 letters.
import json, sys
S = json.load(open(sys.argv[1]))
txt = ''.join(s['text']+'\n' for s in S if s.get('size')==11.0 and s.get('font')=='TimesNewRomanPSMT' and 158<=s['page']<=186)
L = [ord(c.lower())-97 for c in txt if c.isascii() and c.isalpha()]
W = [0, 8, 4, 8, 11, 12]
ph = int(sys.argv[2]) if len(sys.argv) > 2 else 5
R = [(L[i] - W[(i+ph)%6]) % 26 for i in range(len(L))]
s = "".join(chr(97+r) for r in R)
open(sys.argv[3], "w").write(s)
for i in range(7000, len(s), 96):
    print(i, s[i:i+96])
