"""Thematic 36-letter Vigenere key candidates: all cyclic 36-letter windows of theme strings."""
import itertools, re, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = {'KETER': ['KETER', 'KETHER'], 'HOKMA': ['HOKMA', 'CHOKMAH', 'CHOKHMAH', 'HOKHMAH', 'HOCHMA', 'CHOCHMAH', 'HOKMAH'], 'BINAH': ['BINAH', 'BINA'],
     'HESED': ['HESED', 'CHESED', 'CHESSED'], 'GEVURAH': ['GEVURAH', 'GEBURAH', 'GEVURA', 'GHEVURAH'], 'TIFERET': ['TIFERET', 'TIPHARETH', 'TIFERETH', 'TIPHERETH'],
     'NETZAH': ['NETZAH', 'NETZACH', 'NEZACH', 'NETSAH'], 'HOD': ['HOD'], 'YESOD': ['YESOD', 'JESOD', 'IESOD'], 'MALKUT': ['MALKUT', 'MALKUTH', 'MALCHUT', 'MALKHUT', 'MALCHUTH'], 'DAAT': ['DAAT', 'DAATH']}
orders = [['KETER', 'BINAH', 'HOKMA', 'GEVURAH', 'HESED', 'TIFERET', 'NETZAH', 'HOD', 'YESOD', 'MALKUT'],
          ['KETER', 'HOKMA', 'BINAH', 'HESED', 'GEVURAH', 'TIFERET', 'NETZAH', 'HOD', 'YESOD', 'MALKUT'],
          ['KETER', 'HOKMA', 'BINAH', 'DAAT', 'HESED', 'GEVURAH', 'TIFERET', 'NETZAH', 'HOD', 'YESOD', 'MALKUT']]
out = set()
def windows(s):
    s = re.sub('[^A-Z]', '', s.upper())
    if len(s) < 36: s2 = (s * (36 // max(1, len(s)) + 2))
    else: s2 = s + s[:35]
    for i in range(len(s)): out.add(s2[i:i + 36]) if len(s2[i:i + 36]) == 36 else None
for o in orders:
    for oo in (o, o[::-1]):
        base = [S[x][0] for x in oo]; windows(''.join(base))
        for i, x in enumerate(oo):            # one-spelling-change variants
            for v in S[x][1:]:
                b2 = base[:]; b2[i] = v; windows(''.join(b2))
        windows(''.join(S[x][1] if len(S[x]) > 1 else S[x][0] for x in oo))
heb = 'ALEPH BET GIMEL DALET HE VAV ZAYIN HET TET YOD KAF LAMED MEM NUN SAMEKH AYIN PE TSADI QOF RESH SHIN TAV'
phr = [heb, 'TREE OF LIFE', 'ALBERO DELLA VITA', 'ARBOR VITAE', 'ETZ HAYIM', 'ETZ CHAIM', 'KABBALAH', 'CABALA', 'SEFIROT', 'SEPHIROTH', 'EIN SOF', 'AIN SOPH AUR',
       'CHALLENGE FOR YOU ALL DECODE THIS TEXT I USED THREE HISTORIC LEVELS OF ENCRYPTION SO GOOD LUCK',
       'GALLIA EST OMNIS DIVISA IN PARTES TRES', 'VIRTUTI OMNIA PARENT', 'ALEA IACTA EST', 'VENI VIDI VICI', 'SENATUS POPULUSQUE ROMANUS', 'COMMENTARII DE BELLO GALLICO',
       'GAIUS IULIUS CAESAR', 'GIOVAN BATTISTA BELLASO', 'BLAISE DE VIGENERE', 'FRANCIS BACON', 'VIGENERE INVERSION COLUMN TRANSPOSITION BACON',
       'IN THE BEGINNING GOD CREATED THE HEAVEN AND THE EARTH', 'IN PRINCIPIO CREAVIT DEUS CAELUM ET TERRAM', 'IN PRINCIPIO ERAT VERBUM ET VERBUM ERAT APUD DEUM',
       'NEL MEZZO DEL CAMMIN DI NOSTRA VITA MI RITROVAI PER UNA SELVA OSCURA', 'HISTORICAL PUT', 'SPICE MUST FLOW', 'FEAR IS THE MIND KILLER', 'WINTER IS COMING',
       'ONE RING TO RULE THEM ALL ONE RING TO FIND THEM', 'DEUS VULT', 'MEMENTO MORI', 'CARPE DIEM', 'SIC TRANSIT GLORIA MUNDI', 'ORA ET LABORA', 'SI VIS PACEM PARA BELLUM']
for p in phr: windows(p)
# cover-text windows (letters of the Latin carrier)
cov = re.sub('[^A-Za-z]', '', open(R + '/src/cover_text.txt').read()).upper()
for i in range(len(cov) - 35): out.add(cov[i:i + 36])
for k in sorted(out): print(k)
