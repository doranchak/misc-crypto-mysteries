#!/usr/bin/env python3
"""EVANGYLIUM (u/Qui_hirukozedzhi, r/Cipher 1yhcm0w + r/ciphers 1yhcm7i, 2026-12-10).

Verifies the solution end to end:
  * tableau on page 3 = keyed Vigenere ("Kryptos" style) with alphabet EVANGYLIUM...,
    plain A-Z header and A-Z row labels:  C = KA[(p + k) mod 26]
  * four parts, key restarting at each part:
      1  THEEVILDEAD          (Q1: the film in the cinema)
      2  GRANDMADEAD          (Q2: "Grandma Death", as actually used: 11 letters)
      3  TANGENT              (Q3: bold letters in the letter)
      4  THEMANIPULATEDDEAD   (Q4: what Frank is)
  * '?' and '5' pass through unchanged
  * one ciphertext letter (M, encrypting the C of "COMES") is missing between rows 4 and 5
  * part 3 hides SOCIETY in every 5th letter
Run:  python3 solve.py
"""
import json, os, sys

KA = "EVANGYLIUMBCDFHJKOPQRSTWXZ"
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

ROWS = """TSOPHUNSXDIHCS
AHJQKBGXWXAYZH
QKOUKZJTJNPJNW
ONVRGMHDANJCCD
PKZEGOGFILBIPU
TGGUEUBIDI?POX
LBKYOSGSZPGFSW
GIQUTMYGYKYDNW
QIWFIVZQGRUQBB
JLVKKCOPBNZBIO
PDPTWIIWSCSIGX
OXONQMTORG?ERG
ZTJISHVQSOCSRO
ZCSCDCOBVAWBQS
YUEOYJR5JHGYLV
TPRWUTWBITGOYC
PWUPD?""".split()
CT = "".join(ROWS)

# plaintext as enciphered: ASSUMEVERYTHING really has one E (no key slip there), and the C in [C]OMES
# is present here although its ciphertext letter is missing on the page
PARTS = [
    ("THEEVILDEAD", "DONOTASSUMEVERYTHINGEVERYBEGINNINGISLIKEATRAINAFTERALLITCOMESTOANENDDONOTBEAFRAID", "?"),
    ("GRANDMADEAD", "MAYTHEFORESTBEASLEEPITDOESNTMATTERWHOWHERETHEYGONELOOKATTHEPASTTHERELIESYOURANSWERS", "?"),
    ("TANGENT", "HURTSCOCOONRESCUETHISTLEEXPERTIZENYMPH", "5"),
    ("THEMANIPULATEDDEAD", "WHATGOODAMIDTHESEOMEOLIFE", "?"),
]
DROPPED = (0, 56)  # part index, plaintext index whose ciphertext letter is absent


def enc(pt, key):
    return "".join(KA[(AZ.index(p) + AZ.index(key[j % len(key)])) % 26] for j, p in enumerate(pt))


def dec(ct, key):
    return "".join(AZ[(KA.index(c) - AZ.index(key[j % len(key)])) % 26] for j, c in enumerate(ct))


def main():
    # 1. tableau on page 3: row r (label A+r) = KA rotated left by r
    tableau = [KA[r:] + KA[:r] for r in range(26)]
    assert tableau[0] == "EVANGYLIUMBCDFHJKOPQRSTWXZ" and tableau[25].startswith("ZEVANG")

    # 2. re-encrypt the four plaintexts and compare to the page
    rebuilt = []
    for n, (key, pt, sep) in enumerate(PARTS):
        c = enc(pt, key)
        if n == DROPPED[0]:
            missing = c[DROPPED[1]]
            c = c[:DROPPED[1]] + c[DROPPED[1] + 1:]
        rebuilt.append(c + sep)
    rebuilt = "".join(rebuilt)
    print("ciphertext length", len(CT), "rebuilt", len(rebuilt), "identical:", rebuilt == CT)
    print("missing ciphertext letter between rows 4 and 5:", missing)
    assert rebuilt == CT

    # 3. decrypt the page as it stands, part by part (key restarts after every '?' / '5')
    segs, cur = [], ""
    for ch in CT:
        if ch.isalpha(): cur += ch
        else: segs.append((cur, ch)); cur = ""
    out = []
    for (seg, sep), (key, _, _) in zip(segs, PARTS):
        p = dec(seg, key)
        out.append({"key": key, "ct": seg, "pt": p, "sep": sep})
        print(f"{key:20s} {p}{sep}")
    # part 1 as printed: the phase slips by one after ...ALLIT, because one CT letter is gone
    p1 = out[0]["ct"]
    fixed = dec(p1[:56], "THEEVILDEAD") + "[C]" + "".join(
        AZ[(KA.index(c) - AZ.index("THEEVILDEAD"[(j + 1) % 11])) % 26] for j, c in enumerate(p1) if j >= 56)
    print("part 1 with the slip repaired:", fixed)

    # 4. hidden word in part 3: every 5th letter
    p3 = PARTS[2][1]
    print("part 3, letters 5,10,15,...:", p3[4::5])
    assert p3[4::5] == "SOCIETY"

    # 5. Q3 key from the bold letters on page 1 (deTails, whAt, raNdom, meaninG, thE, staNd, beneaTh)
    bold = "".join(w[i] for w, i in [("details", 2), ("What", 2), ("random", 2), ("meaning", 6),
                                     ("the", 2), ("stand", 3), ("beneath", 5)]).upper()
    print("bold letters:", bold); assert bold == "TANGENT"

    json.dump({"ct": CT, "rows": ROWS, "ka": KA, "parts": out}, open(os.path.join(os.path.dirname(__file__) or ".", "work", "solution.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
