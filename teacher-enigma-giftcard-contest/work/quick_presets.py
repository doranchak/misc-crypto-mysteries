"""Try web-tool presets and Turing-themed keys; report only whether the decryption starts with THE + bigram score."""
import itertools, sys
sys.path.insert(0, '.')
from enigma import enigma, A
CT = "fmpmbgidhaltdbfhtvpjscmklrvvabpzmownxlmospnzeqjleuitmunut".upper()
presets = [
    dict(rotors=("I","II","III"), reflector="B", rings="AAA", start="AAA"),
    dict(rotors=("I","I","I"), reflector="B", rings="AAA", start="AAA"),
    dict(rotors=("VI","I","III"), reflector="B", rings="AAA", start="AQL", plugs="BQ CR DI EJ KW MT OS PX UZ GH"),
    dict(rotors=("VI","I","III"), reflector="B", rings="AAA", start="AQL"),
    dict(rotors=("VI","I","III"), reflector="B", rings="AAA", start="AAA", plugs="BQ CR DI EJ KW MT OS PX UZ GH"),
    dict(rotors=("I","II","III"), reflector="B", rings="AAA", start="AAA", plugs="BQ CR DI EJ KW MT OS PX UZ GH"),
]
hits = 0
for p in presets:
    pt = enigma(CT, **p)
    print(p, "THE" if pt.startswith("THE") else "-", pt[:3])
# Turing-themed start words with common orders / reflectors / ring words
words = ["TUR","ALN","AMT","ADA","BOM","BMB","ENI","ALA","TUA","AMT","HUT","BPK","BLE","JUN","GCH","GCC","ATR","ADT","IMI","IMG","CAT","KEY","ABC","XYZ","ZZZ","MMM"]
num = []
for a,b,c in [(23,6,12),(7,6,54),(19,12,54),(1,9,12),(12,6,23),(6,23,12),(19,12,12),(23,6,19),(1,2,3),(3,2,1)]:
    num.append("".join(A[(x-1)%26] for x in (a,b,c)))
    num.append("".join(A[x%26] for x in (a,b,c)))
orders = list(itertools.permutations(["I","II","III","IV","V"],3))
for w in words+num:
    for ro in orders:
        for refl in "BC":
            for rg in ["AAA", w]:
                pt = enigma(CT, rotors=ro, reflector=refl, rings=rg, start=w)
                if pt.startswith("THE"):
                    hits += 1
                    print("THE-hit", w, ro, refl, rg)
print("themed hits", hits)
