# Map zip payload numbers to Greek numerals and test boustrophedon line lengths (score by common Greek words)
import sys, re
t = open(sys.argv[1], encoding='utf-8').read()
MORSE = {'—————': '0', '·————': '1', '··———': '2', '···——': '3', '····—': '4', '·····': '5', '—····': '6', '——···': '7', '———··': '8', '————·': '9'}
toks = re.findall(r'[0-9A-F]+|[·—]+(?::[·—]+)*', t)
nums = []
for tk in toks:
    if tk[0] in '·—':
        nums.append(int(''.join(MORSE[d] for d in tk.split(':'))))
    else:
        # split concatenated hex numbers: values are of form d*10^k; try 2- or 3-digit chunks
        s = tk
        while s:
            for w in (3, 2):
                v = int(s[:w], 16)
                ok = len(s) >= w and (v in (1,2,3,4,5,6,7,8,9) or (v % 10 == 0 and v // 10 in range(1, 10)) or (v % 100 == 0 and v // 100 in range(1, 10)))
                if ok and (len(s) - w) % 2 == 0 or (ok and len(s) == w):
                    nums.append(v); s = s[w:]; break
            else:
                raise SystemExit('bad hex ' + tk)
greek = {1:'α',2:'β',3:'γ',4:'δ',5:'ε',6:'ϛ',7:'ζ',8:'η',9:'θ',10:'ι',20:'κ',30:'λ',40:'μ',50:'ν',60:'ξ',70:'ο',80:'π',90:'ϙ',100:'ρ',200:'σ',300:'τ',400:'υ',500:'φ',600:'χ',700:'ψ',800:'ω',900:'ϡ'}
g = ''.join(greek[v] for v in nums)
print(len(nums), 'letters'); print(g)
open(sys.argv[2], 'w', encoding='utf-8').write(g)
words = ['και', 'του', 'της', 'των', 'τον', 'την', 'προς', 'εις', 'απο', 'ουκ', 'γαρ', 'αυτου', 'μετα', 'επι', 'δε', 'το', 'τα', 'ο', 'η', 'εν', 'ως', 'ουν']
def score(s): return sum(s.count(w) * len(w) ** 2 for w in words)
res = []
for L in range(2, 128):
    lines = [g[i:i + L] for i in range(0, len(g), L)]
    for par in (0, 1):
        s = ''.join(l[::-1] if k % 2 == par else l for k, l in enumerate(lines))
        res.append((score(s), L, par))
res.sort(reverse=True)
print('plain score', score(g), 'reversed', score(g[::-1]))
print(res[:10])
