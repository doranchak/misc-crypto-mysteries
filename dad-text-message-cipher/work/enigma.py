"""Enigma I / M3 brute force, as an online tool's default (e.g. cryptii) would set it up:
rotors I-V in every order (60), every start position (26^3), ring settings AAA,
empty plugboard, reflector UKW-B or UKW-C.  Vectorised over start positions.
Prints best scores/settings only.
usage: python3.11 enigma.py [ciphertext] [tag]"""
import sys, itertools
import numpy as np
import lm

ROT = {"I": ("EKMFLGDQVZNTOWYHXUSPAIBRCJ", "Q"), "II": ("AJDKSIRUXBLHWTMCQGZNPYFVOE", "E"),
       "III": ("BDFHJLCPRTXVZNYEIWGAKMUSQO", "V"), "IV": ("ESOVPZJAYQUIRHXLNFTGKDCMWB", "J"),
       "V": ("VZBRGITYUPSDNHLXAWMJQOFECK", "Z")}
REF = {"B": "YRUHQSLDPXNGOKMIEBFZCWVJAT", "C": "FVPJIAOYEDRZXWGCTKUQSBNMHL"}


def tables(name):
    w, notch = ROT[name]
    f = np.array([ord(c) - 65 for c in w])
    b = np.argsort(f)
    return f, b, ord(notch) - 65


def run(C, order, refl, ring=(0, 0, 0)):
    """Decrypt C for all 17576 start positions at once -> (17576, L)."""
    L, M, R = [tables(n) for n in order]
    ref = np.array([ord(c) - 65 for c in REF[refl]])
    pos = np.array(list(itertools.product(range(26), repeat=3)))   # left, mid, right
    pl, pm, pr = pos[:, 0].copy(), pos[:, 1].copy(), pos[:, 2].copy()
    out = np.empty((pos.shape[0], C.size), dtype=np.int64)
    for i, c in enumerate(C):
        # stepping (with double step of the middle rotor)
        mid_at_notch = pm == M[2]
        right_at_notch = pr == R[2]
        pl = np.where(mid_at_notch, (pl + 1) % 26, pl)
        pm = np.where(mid_at_notch | right_at_notch, (pm + 1) % 26, pm)
        pr = (pr + 1) % 26
        x = np.full(pos.shape[0], c)
        for (f, b, n), p, rg in ((R, pr, ring[2]), (M, pm, ring[1]), (L, pl, ring[0])):
            x = (f[(x + p - rg) % 26] - p + rg) % 26
        x = ref[x]
        for (f, b, n), p, rg in ((L, pl, ring[0]), (M, pm, ring[1]), (R, pr, ring[2])):
            x = (b[(x + p - rg) % 26] - p + rg) % 26
        out[:, i] = x
    return out, pos


if __name__ == "__main__":
    ct = sys.argv[1] if len(sys.argv) > 1 else lm.CT
    tag = sys.argv[2] if len(sys.argv) > 2 else "ct"
    C = lm.toi(ct)
    best = []
    for refl in ("B", "C"):
        for order in itertools.permutations(["I", "II", "III", "IV", "V"], 3):
            P, pos = run(C, order, refl)
            sc = lm.score_batch(P)
            j = int(np.argmax(sc))
            best.append((float(sc[j]), refl, "-".join(order), "".join(chr(65 + v) for v in pos[j])))
    best.sort(reverse=True)
    with open(f"../results/enigma_{tag}.tsv", "w") as f:
        f.write("score\treflector\trotors\tstart\n")
        for r in best:
            f.write("%.1f\t%s\t%s\t%s\n" % r)
    for r in best[:5]:
        print("%.1f\t%s\t%s\t%s" % r)
