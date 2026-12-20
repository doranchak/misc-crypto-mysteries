"""Glyph table for the Sebald Busch cryptogram (WLB Stuttgart R 16 Stoe 1, image 00000807).

Every entry = one cipher symbol: (line, glyph label, x0, y0, x1, y1) in pixels of
src/00000807.jpg (2913 x 4082).  Labels follow Gerry's refined transcription
(blog comment #869) plus one extra label '6' for the hapax 6/delta-shaped sign in
the Nuremberg word, which Gerry wrote as O.  Words are separated by None.
Run:  python3.11 -I work/glyphs.py   (writes results/glyphs.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

G = [
 # ---- line 1 : HILF MUTER GOTS UON HI[MM]EL UOR LAID
 (1,'G',375,637,472,705),(1,'A',478,660,522,692),(1,'O',522,623,593,703),(1,'L',600,657,645,697),None,
 (1,'P',655,655,738,700),(1,'E',740,656,787,698),(1,'C',790,655,828,700),(1,'H',836,655,856,692),(1,'D',860,652,920,690),None,
 (1,'J',975,645,1025,683),(1,'F',1026,648,1065,682),(1,'C',1067,645,1103,700),(1,'Q',1112,643,1160,700),None,
 (1,'E',1190,644,1254,684),(1,'F',1260,648,1302,680),(1,'K',1306,644,1374,728),None,
 (1,'G',1355,615,1465,662),(1,'A',1465,630,1520,670),(1,'K',1525,630,1580,710),(1,'K',1575,627,1632,707),(1,'H',1627,627,1648,668),(1,'O',1660,585,1717,670),None,
 (1,'E',1786,634,1834,674),(1,'F',1836,642,1882,674),(1,'D',1884,638,1938,678),None,
 (1,'O',2030,600,2086,674),(1,'B',2094,642,2118,662),(1,'A',2134,630,2186,670),(1,'I',2190,610,2254,658),None,
 # ---- line 2 : UND SCANDEN ICH FAR DO HIN GEN [N]IRNBERG
 (2,'E',412,740,462,788),(2,'K',462,748,504,824),(2,'I',504,728,564,780),None,
 (2,'Q',600,745,668,812),(2,'S',675,735,720,768),(2,'B',732,742,755,762),(2,'K',767,735,818,802),(2,'I',830,710,880,760),(2,'H',898,722,916,752),(2,'K',932,722,982,800),None,
 (2,'A',1094,732,1134,764),(2,'S',1150,724,1186,760),(2,'G',1190,728,1250,756),None,
 (2,'L',1302,728,1334,758),(2,'B',1334,740,1356,758),(2,'D',1362,732,1430,760),None,
 (2,'I',1466,704,1534,760),(2,'F',1554,732,1594,760),None,
 (2,'G',1634,722,1698,758),(2,'A',1710,722,1750,750),(2,'K',1766,722,1826,798),None,
 (2,'J',1878,702,1925,762),(2,'H',1925,735,1945,762),(2,'K',1950,726,2000,802),None,
 (2,'E',1998,730,2050,765),(2,'A',2045,732,2092,765),(2,'D',2100,735,2150,765),(2,'K',2155,730,2225,798),(2,'6',2222,690,2275,755),(2,'H',2275,725,2292,758),(2,'D',2302,725,2342,765),(2,'J',2360,725,2402,760),None,
 # ---- line 3 : ACTUM AN TAG SANT SEBASTIANS TAG  (+ plain 'ao 1517')
 (3,'B',430,835,462,862),(3,'S',480,822,525,860),(3,'C',535,818,570,928),(3,'E',585,825,638,858),(3,'P',640,825,692,930),None,
 (3,'B',756,822,784,850),(3,'K',800,814,880,898),None,
 (3,'C',916,814,948,910),(3,'B',972,804,1004,840),(3,'J',1016,804,1048,844),None,
 (3,'Q',1110,812,1156,848),(3,'B',1168,816,1188,836),(3,'K',1200,812,1255,892),(3,'C',1252,812,1284,848),None,
 (3,'Q',1376,820,1412,848),(3,'H',1418,812,1434,844),(3,'R',1448,800,1512,844),(3,'B',1520,824,1548,844),(3,'Q',1560,806,1604,842),(3,'C',1612,806,1648,894),(3,'A',1656,806,1700,842),(3,'B',1712,810,1744,830),(3,'K',1752,802,1816,890),(3,'Q',1816,810,1850,846),None,
 (3,'C',1912,830,1952,918),(3,'B',1972,822,2000,854),(3,'J',2024,830,2058,858),None,
]
PLAIN_DATE_BOX = (2122, 836, 2434, 908)   # "ao 1517" written in clear

# glyph label -> (short description, plaintext letter)
KEY = {
 'B': ('single dot', 'A'),
 'R': ('crossed stem with hook (hapax)', 'B'),
 '6': ('6/delta shape with ascender to upper right (hapax)', 'B'),
 'S': ('dotted i', 'C'),
 'I': ('three dots (therefore sign)', 'D'),
 'H': ('dotless i / short stroke', 'E'),
 'L': ('c or Gamma with top bar', 'F'),
 'J': ('hooked t / tau', 'G'),
 'G': ('2 / z shape', 'H'),
 'A': ('small inverted v', 'I'),
 'O': ('lambda, ascender to upper left', 'L'),
 'P': ('inverted v, LEFT leg long', 'M'),
 'K': ('inverted v, RIGHT leg long', 'N'),
 'F': ('o', 'O'),
 'D': ('e shape', 'R'),
 'Q': ('9 with long tail swept to lower left', 'S'),
 'C': ('9 / rho with short straight stem', 'T'),
 'E': ('v', 'U'),
}

def words():
    out, cur = [], []
    for g in G:
        if g is None:
            out.append(cur); cur = []
        else:
            cur.append(g)
    if cur: out.append(cur)
    return out

def lines_text():
    res = {1: [], 2: [], 3: []}
    for w in words():
        res[w[0][0]].append(''.join(g[1] for g in w))
    return [' '.join(res[k]) for k in (1, 2, 3)]

if __name__ == '__main__':
    data = []
    for wi, w in enumerate(words()):
        for g in w:
            line, lab, x0, y0, x1, y1 = g
            data.append(dict(line=line, word=wi, label=lab, box=[x0, y0, x1, y1], plain=KEY[lab][1]))
    json.dump(dict(glyphs=data, date_box=PLAIN_DATE_BOX,
                   key={k: dict(desc=v[0], plain=v[1]) for k, v in KEY.items()}),
              open(os.path.join(ROOT, 'results', 'glyphs.json'), 'w'), indent=1)
    for t in lines_text():
        print(t)
    print(len(data), 'symbols')
