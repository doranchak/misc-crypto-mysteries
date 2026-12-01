#!/usr/bin/env python3
"""Search for a Vigenere layer on either side of a fixed Enigma configuration.

For each Enigma configuration below, each order (Vigenere applied to the Enigma output, or
before it), each direction (+key / -key) and each key period 1..14, hill-climb the key with
random restarts, scoring the result by mean log10 English quadgram probability.

Found: undo Vigenere with key SECRETS (period 7; 14 = SECRETSSECRETS), then Enigma with
rotor I in all three slots, positions 1, rings 1, UKW B, plugboard bq cr di ej kw mt os px uz gh.
Score -4.445 (English range); the next best candidate scored -5.86 (noise).

Run:  python3 vigenere_enigma_hillclimb.py path/to/english_quadgrams.txt
      (quadgram file: lines of "TION 13168375")
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from solve import A, enigma  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PB = "bq cr di ej kw mt os px uz gh"
CONFIGS = {  # name -> (rotors, positions)
    "I-II-III 1,1,1": (("I", "II", "III"), (1, 1, 1)),
    "VI-I-III 1,17,12 (cryptii landing preset)": (("VI", "I", "III"), (1, 17, 12)),
    "VI-I-III 1,1,1": (("VI", "I", "III"), (1, 1, 1)),
    "I-I-I 1,1,1 (fresh cryptii brick)": (("I", "I", "I"), (1, 1, 1)),
}


def load_quadgrams(path):
    q, tot = {}, 0
    for line in open(path):
        g, c = line.split()
        q[g] = int(c)
        tot += int(c)
    return {g: math.log10(c / tot) for g, c in q.items()}, math.log10(0.01 / tot)


def main():
    Q, floor = load_quadgrams(sys.argv[1])

    def score(t):
        t = "".join(c for c in t if c in A)
        return sum(Q.get(t[i:i + 4], floor) for i in range(len(t) - 3)) / (len(t) - 3)

    def vig(t, key, sign):
        out, j = [], 0
        for c in t:
            if c in A:
                out.append(A[(A.index(c) + sign * key[j % len(key)]) % 26])
                j += 1
            else:
                out.append(c)
        return "".join(out)

    bits = open(os.path.join(HERE, "..", "binary.txt")).read().split()
    ct = "".join(chr(int(b, 2)) for b in bits)
    random.seed(1)
    results = []
    for name, (rotors, pos) in CONFIGS.items():
        e_ct = enigma(ct, rotors, pos, plugboard=PB)
        for order in ("vigenere-outside", "vigenere-inside"):
            for sign in (-1, 1):
                for per in range(1, 15):
                    if order == "vigenere-outside":   # ct = Vig(Enigma(P)): undo Vig, then Enigma
                        f = lambda k: enigma(vig(ct, k, sign), rotors, pos, plugboard=PB)
                    else:                             # ct = Enigma(Vig(P)): Enigma, then undo Vig
                        f = lambda k: vig(e_ct, k, sign)
                    best = None
                    for _ in range(4):
                        key = [random.randrange(26) for _ in range(per)]
                        cur, improved = score(f(key)), True
                        while improved:
                            improved = False
                            for i in range(per):
                                for v in range(26):
                                    k2 = key[:]
                                    k2[i] = v
                                    s = score(f(k2))
                                    if s > cur + 1e-9:
                                        cur, key, improved = s, k2, True
                        if best is None or cur > best[0]:
                            best = (cur, "".join(A[x] for x in key), f(key))
                    results.append((best[0], name, order, sign, per, best[1], best[2]))
    results.sort(reverse=True)
    for r in results[:8]:
        print("%.3f  %-42s %-17s %+d  p=%-2d %-14s %s" % (r[0], r[1], r[2], r[3], r[4], r[5], r[6][:70]))


if __name__ == "__main__":
    main()
