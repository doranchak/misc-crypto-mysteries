#!/usr/bin/env python3
"""Greg James "captured" note (BBC Radio 1, Feb 2020): verify the Enigma solution.

Key (recovered with the software bombe in work/bombe.c):
  Enigma I, rotors V II I (left to right), reflector UKW-B,
  rings A A J (01 01 10), start positions B P Q,
  plugboard AP JN OW QX UZ (5 cables).
Equivalent forms include rings A L J / start B A Q (see work/equivalents.txt).

Run:  python3 -I solve.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "work"))
from enigma import enigma  # noqa: E402

CT = "PYAPQIEPOFTECYKAZBFQMWIGYZXWCXIVRLHVXYIGQXXCMKDMLRLVGGGAGPWKWYWBVPDKQMOHGJDEV"
STRIP = "NOTECAPTUREIDEA"
REDDIT = "LETSPUTREDSCARVESONOTHERPEOPLETODETRACTATTENTIONFROMTHETWOOFUS"
KEY = dict(rotors=("V", "II", "I"), reflector="B", rings="AAJ", start="BPQ", plugs="AP JN OW QX UZ")

pt = enigma(CT, KEY["rotors"], KEY["reflector"], KEY["rings"], KEY["start"], KEY["plugs"])
print("ciphertext:", " ".join(CT[i:i + 5] for i in range(0, len(CT), 5)))
print("plaintext: ", pt)
assert pt == STRIP + REDDIT, "decryption does not match"
assert enigma(pt, KEY["rotors"], KEY["reflector"], KEY["rings"], KEY["start"], KEY["plugs"]) == CT
assert enigma(CT, KEY["rotors"], "B", "ALJ", "BAQ", KEY["plugs"]) == pt   # equivalent setting
assert enigma("AAAAA", ("I", "II", "III"), "B", "AAA", "AAA") == "BDZGO"   # standard test vector
same = sum(a == b for a, b in zip(CT, pt))
print(f"letters enciphered to themselves: {same} of {len(CT)} (Enigma never does this)")
print(f"length check: strip {len(STRIP)} + Reddit plaintext {len(REDDIT)} = {len(STRIP) + len(REDDIT)} = ciphertext {len(CT)}")
print("all checks passed")
