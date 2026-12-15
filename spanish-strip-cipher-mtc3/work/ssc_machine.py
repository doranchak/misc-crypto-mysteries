"""Reference implementation of the MTC3 Spanish Strip Cipher machine (Figure 1 of the challenge PDFs):
keyword -> random alphabet (keyword-mixed 27-letter alphabet with Ñ written in rows of len(unique keyword),
read down the columns left to right), initial position 'X in Y' (random letter X under ordered letter Y),
homophone table columns indexed by the ordered alphabet. Verifies the PDF's worked examples."""
ORD = "ABCDEFGHIJKLMNÑOPQRSTUVWXYZ"
FIG1 = {"A": "10 37 61 81", "B": "12 56 99", "C": "20 44 55 82", "D": "32 54 77", "E": "36 45 60 95",
        "F": "30 59 68 86", "G": "11 38 78", "H": "21 53 62", "I": "18 46 75 88", "J": "31 74 80",
        "K": "17 39 57 96", "L": "23 63 83", "M": "13 47 76 97", "N": "33 64 94", "Ñ": "19 40 87",
        "O": "22 65 58", "P": "28 48 73", "Q": "15 51 93", "R": "26 49 85", "S": "16 41 89",
        "T": "24 66 72", "U": "29 50 90", "V": "34 42 84", "W": "25 67 71 92", "X": "35 70 98",
        "Y": "27 52 79", "Z": "14 43 69 91"}

def random_alphabet(keyword):
    kw = []
    for c in keyword.upper():
        if c in ORD and c not in kw: kw.append(c)
    seq = kw + [c for c in ORD if c not in kw]
    w = len(kw)
    rows = [seq[i:i + w] for i in range(0, len(seq), w)]
    return "".join(r[j] for j in range(w) for r in rows if j < len(r))

def strip_under(keyword, pos):          # pos like "B in C"
    ra = random_alphabet(keyword); x, y = pos.upper().split(" IN ")
    off = ra.index(x) - ORD.index(y)
    return {ORD[i]: ra[(i + off) % 27] for i in range(27)}   # ordered letter -> random letter

def key_from(keyword, pos, table=FIG1):
    und = strip_under(keyword, pos)
    return {und[o]: table[o].split() for o in ORD}           # plaintext letter -> homophones

def encrypt(pt, key):
    used = {}; out = []
    for c in pt:
        hs = key[c]; k = used.get(c, 0); out.append(hs[k % len(hs)]); used[c] = k + 1
    return out

def decrypt(ct, key):
    inv = {h: l for l, hs in key.items() for h in hs}
    return "".join(inv[h] for h in ct)

if __name__ == "__main__":
    print(random_alphabet("cryptool"))
    k = key_from("cryptool", "B in C")
    print(" ".join(encrypt("UNIVERSIDAD", k)), "| expected 36 22 14 18 17 12 10 43 11 27 38")
    print(decrypt("10 17 35 12 39 33".split(), k), "| expected SECRET")
    print("A ->", k["A"], "| expected 27 52 79")
