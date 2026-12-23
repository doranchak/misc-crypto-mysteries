# Decoders for the systems used across u/xtu83rkd's posts; prints the decodes used in the report.
import re
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
# 1) 7x4 "wrap" coordinate grid: letters run in rows of 7 starting at column C and wrap to A,B of the same row
WRAP = {}
for n, ch in enumerate(A):
    WRAP[("abcdefg"[(n % 7 + 2) % 7] + str(n // 7 + 1)).upper()] = ch
# digits: 1-7 in row "05" (C..G, A, B), 8,9,0 in row "15" (C, D, E)  (from D05=2, E05=3, C15=8, D15=9)
for k, d in enumerate("1234567890"):
    WRAP[("abcdefg"[(k % 7 + 2) % 7] + str(k // 7) + "5").upper()] = d
def wrap(s): return ''.join(WRAP.get(t.upper(), '?') for t in re.findall(r'[A-Ga-g]\d5?(?!\d)', s)) if s else ''
def wrap_tokens(s): return re.findall(r'[A-Ga-g](?:[01]5|\d)', s)
def wrapdec(s): return ''.join(WRAP.get(t.upper(), '?') for t in wrap_tokens(s))
# 2) phone keypad multi-tap: key digit + tap count
KP = {2: "ABC", 3: "DEF", 4: "GHI", 5: "JKL", 6: "MNO", 7: "PQRS", 8: "TUV", 9: "WXYZ"}
def keypad(pairs): return ''.join(KP[int(p[0])][int(p[1]) - 1] if int(p[0]) in KP and int(p[1]) <= len(KP[int(p[0])]) else '?' for p in pairs)
# 3) Polybius, 5 columns A-Y in rows + Z alone in row 6
def poly(pairs, order='colrow'):
    out = ''
    for p in pairs:
        a, b = int(p[0]), int(p[1])
        col, row = (a, b) if order == 'colrow' else (b, a)
        n = (row - 1) * 5 + (col - 1)
        out += A[n] if 0 <= n < 26 and 1 <= col <= 5 else '?'
    return out
def caesar(s, k): return ''.join(A[(A.index(c) + k) % 26] if c in A else c for c in s.upper())
P = lambda s: re.findall(r'\d\d', s.replace(',', ' ').replace('>', ' ').replace('.', ' '))
out = []
def show(label, val): out.append(f"{label}: {val}")
show("ceyck1 title 22>35>35>14>32>51>13>31 (Polybius row-col)", poly(P("22>35>35>14>32>51>13>31"), 'rowcol'))
show("ceyck1 SIGNED BY 21.53.31.11 (col-row)", poly(P("21 53 31 11")))
show("ceyck1 / cf7zju 31 11 23 11 11 (col-row)", poly(P("31 11 23 11 11")))
show("cfakds handle s 51 11 n 31 11 l 11 11", 's' + poly(['51', '11']).lower() + 'n' + poly(['31', '11']).lower() + 'l' + poly(['11', '11']).lower())
show("cfkwv3 title (keypad)", ' '.join(keypad(P(w)) for w in "61 32 74 74 21 41 32|61 82 61 22 32 73|33 63 73|23 53 82 32".split('|')))
show("cflufj title (col-row)", ' '.join(poly(P(w)) for w in "12 53 34 34 51 31 54|33 51 44 44 11 22 51|35 42 54 32|43 15 33 21 51 34|35 42 43 44|14 34 42 16 51".split('|')))
show("cflufj OP comment (col-row)", ' '.join(poly(P(w)) for w in "54 32 51|41 15 33 21 51 34|54 32 51|44 33 11 14 54 14".split('|')))
show("cflufj image numbers 23/33/41 (keypad)", keypad(['23', '33', '41']))
show("cfp0zn E1C2C1D3G1F3 D3G3C3 (wrap)", wrapdec("E1C2C1D3G1F3") + ' ' + wrapdec("D3G3C3"))
show("cfx842 B1C3C3F1 G2B3E1F2 (wrap)", wrapdec("B1C3C3F1") + ' ' + wrapdec("G2B3E1F2"))
show("cfx842 image line 2 G3 C3 G2 C4 D1 B2 B1 (wrap)", wrapdec("G3C3G2C4D1B2B1") + '  (D2 for D1 -> ' + wrapdec("G3C3G2C4D2B2B1") + ')')
show("cfx842 image 63 62 53 93 / 43 32 / 23 63 62 81 73 63 53 74 / 43 81 (keypad)", ' '.join(keypad(P(w)) for w in "63 62 53 93|43 32|23 63 62 81 73 63 53 74|43 81".split('|')))
show("cfyzbl image columns 81 73 43 23 52 32 31 (keypad)", keypad(['81', '73', '43', '23', '52', '32', '31']))
show("cfyzbl c1F4 (wrap)", wrapdec("c1F4"))
show("cfzn1t C2C3D4 (wrap)", wrapdec("C2C3D4"))
show("cfzn1t 62 21 63 (keypad)", keypad(P("62 21 63")))
show("cfzn1t 23 42 43 51 44 (col-row)", poly(P("23 42 43 51 44")))
show("cfzn1t F1C3G1G3 (wrap)", wrapdec("F1C3G1G3"))
show("cfzn1t 23 63 62 81 21 43 62 (keypad)", keypad(P("23 63 62 81 21 43 62")))
show("cg2ugp title (wrap)", wrapdec("g1b2f1c3a1e1c2c1d3a3g1f3c3b2g1"))
show("cg2ugp OP comment kpixbmz... (Caesar -8)", caesar("kpixbmz bew eqtt jmoqv epmv awtdml", -8))
show("ci4eqg title c1d1e1 (wrap)", wrapdec("c1d1e1"))
show("cjx654 E3 D2 B3 C4A2F1A2G4 G2F4C4A2 (wrap)", ' '.join(wrapdec(w) for w in "E3|D2B3|C4A2F1A2G4|G2F4C4A2".split('|')))
show("cjx654 ... then Caesar -8", ' '.join(caesar(wrapdec(w), -8) for w in "E3|D2B3|C4A2F1A2G4|G2F4C4A2".split('|')))
show("cjx654 MIAG TQSM (Caesar -8)", caesar("MIAG TQSM", -8))
show("cl2l32 A2C1F4 F4C3B3 (wrap)", wrapdec("A2C1F4") + ' ' + wrapdec("F4C3B3"))
show("cl2l32 G1C4G1F3F4C3B2G1 (wrap)", wrapdec("G1C4G1F3F4C3B2G1"))
show("cl2l32 E1C1 / D1G4D2E3C4 (wrap)", wrapdec("E1C1") + ' / ' + wrapdec("D1G4D2E3C4"))
show("cl2l32 E1C1 / D1G4D2E3C4 (wrap, Caesar -8)", caesar(wrapdec("E1C1"), -8) + ' / ' + caesar(wrapdec("D1G4D2E3C4"), -8))
show("cl2l32 D4, C4, D2, A2G4 (wrap)", ' '.join(wrapdec(w) for w in ["D4", "C4", "D2", "A2G4"]))
show("Part 2 keys F2, D15, G4 (wrap)", ' '.join(wrapdec(w) for w in ["F2", "D15", "G4"]))
P2 = "D1 F4 E3 D1 D1 F3 C3 D1 G4 G3 D1 G3 D1 E3 D3 G4 C4 G4 F4 F4 C3 C3 C3 F4 C3 C3 D1 C3 E05 C15 G2 G3 C4 F3 C1 C4 C3 F4 E3 C1 D05 C4 G2"
show("Part 2 coordinates in reading order (wrap)", wrapdec(P2))
show("WRAP grid", ' '.join(f"{k}={v}" for k, v in sorted(WRAP.items(), key=lambda kv: (kv[0][1:], kv[0][0]))))
open('results/decodes.txt', 'w').write('\n'.join(out) + '\n')
print('\n'.join(o for o in out if 'solver' not in o))
