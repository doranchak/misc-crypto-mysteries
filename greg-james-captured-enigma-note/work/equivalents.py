"""Which ring settings / start positions are equivalent to the recovered key?
Rotors V-II-I (left to right). The cipher depends only on the sequence of rotor
offsets (position minus ring) seen at each key press; enumerate every middle and
right (position, ring) pair and keep the ones that reproduce the true sequence.
Run: python3 -I equivalents.py"""
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
NOTCH_M, NOTCH_R = "E", "Q"   # rotor II (middle) and rotor I (right)
N = 77


def seq(pL, rL, pM, rM, pR, rR):
    out = []
    for _ in range(N):
        if A[pM] == NOTCH_M:
            pL, pM = (pL + 1) % 26, (pM + 1) % 26
        elif A[pR] == NOTCH_R:
            pM = (pM + 1) % 26
        pR = (pR + 1) % 26
        out.append(((pL - rL) % 26, (pM - rM) % 26, (pR - rR) % 26))
    return out


true = seq(1, 0, 0, 11, 16, 9)      # start B A Q, rings A L J
mr = []
for pM in range(26):
    for rM in range(26):
        for pR in range(26):
            for rR in range(26):
                for pL0 in (0, 1):          # left start offset 1, or 0 with a double step at press 1
                    if seq(pL0, 0, pM, rM, pR, rR) == true:
                        mr.append((pL0, pM, rM, pR, rR))
print(len(mr), "middle/right (position, ring) combinations x 26 left-ring choices =", len(mr) * 26,
      "of", 26 ** 6, "ring+start settings")
rights = sorted({(A[p], A[r]) for _, _, _, p, r in mr})
print("right rotor (start, ring) forced to:", rights)
mids = sorted({(A[pm], A[rm], pl) for pl, pm, rm, _, _ in mr})
print("middle (start, ring) options:", " ".join(f"{a}/{b}{'*' if pl == 0 else ''}" for a, b, pl in mids))
