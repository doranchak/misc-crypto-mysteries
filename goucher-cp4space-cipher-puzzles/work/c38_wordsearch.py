"""Cipher 38: 20x20 word search of constellation names (60% of cells); leftover 40% = Vigenere ciphertext."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
G = """CHAMAELEONVHVSRASNEM AAAEIIWXGNRZWUOOIQCO VVMTWVBZSMXRFNTZXQDN BNLEATRECALEVIPQYVPO CEVALVTVUWPEVHLHPYAC
SKNGEOPWTSZVMPURTBGE ULSCORPIUSYUALCFMABR HLBBQITAMWIPVESUMVNO CSUNROCIRPACGDLPCEUS UTAPRNTDODRACOMMBVCE
IUTMUULCLMAECSUSAGEP HHMURSSYAFKLXFINSTDV PALLTORCNMXUISPANSPW OSRURANYLXRMNSOTALAM GAQCIAPGACGAEACXTBZU
EAIICOINVILROGSECSIP MMPTAURUSOPOHIESOCDM IZIEWOXSVEGVPTLNRZWO NQCRFVVTNEQAUTEWEANU INDUSUESREPPVATARBIL""".split()
assert len(G) == 20 and all(len(r) == 20 for r in G), [len(r) for r in G]
open(B+'/src/ct/38.txt', 'w').write('\n'.join(G)+'\n')
names = """Andromeda Antlia Apus Aquarius Aquila Ara Aries Auriga Bootes Caelum Camelopardalis Cancer CanesVenatici CanisMajor CanisMinor
Capricornus Carina Cassiopeia Centaurus Cepheus Cetus Chamaeleon Circinus Columba ComaBerenices CoronaAustralis CoronaBorealis Corvus
Crater Crux Cygnus Delphinus Dorado Draco Equuleus Eridanus Fornax Gemini Grus Hercules Horologium Hydra Hydrus Indus Lacerta Leo
LeoMinor Lepus Libra Lupus Lynx Lyra Mensa Microscopium Monoceros Musca Norma Octans Ophiuchus Orion Pavo Pegasus Perseus Phoenix
Pictor Pisces PiscisAustrinus Puppis Pyxis Reticulum Sagitta Sagittarius Scorpius Sculptor Scutum Serpens Sextans Taurus Telescopium
Triangulum TriangulumAustrale Tucana UrsaMajor UrsaMinor Vela Virgo Volans Vulpecula""".upper().split()
D = [(0, 1), (1, 0), (1, 1), (1, -1), (0, -1), (-1, 0), (-1, -1), (-1, 1)]
used = set(); found = []
for w in sorted(names, key=len, reverse=True):
    for r in range(20):
        for c in range(20):
            for dr, dc in D:
                cells = [(r+i*dr, c+i*dc) for i in range(len(w))]
                if all(0 <= a < 20 and 0 <= b < 20 for a, b in cells) and ''.join(G[a][b] for a, b in cells) == w:
                    found.append((w, r, c, dr, dc)); used |= set(cells)
print(len(found), 'words', len(used), 'cells used'); print([f[0] for f in found])
left = ''.join(G[r][c] for r in range(20) for c in range(20) if (r, c) not in used)
print(len(left), left)
for x in vig_solve(left, maxp=15)[:3]: print(round(x[0], 3), x[1:4], x[4][:120])
pt = vig_dec(left, 'CANISMINOR'); print(pt); open(B+'/results/38_plain.txt', 'w').write(pt+'\n(key CANISMINOR; leftover cells after removing the constellation names found)\n')
