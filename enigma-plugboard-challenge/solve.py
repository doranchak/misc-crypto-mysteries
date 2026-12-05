#!/usr/bin/env python3
"""r/codes 1yd7n1t "A challenge" (u/Fckoffpervs): Enigma I with a hidden plugboard.

Stated settings: rotors III II V (left to right), ring settings J I W,
start positions V C U, reflector UKW-B, plugboard unknown.
Ciphertext (spaces kept): PRD FVMN VTAG BV XQVJ NIULVSR VV OGJPZO OOPD QWQTXTT

The word lengths 3 4 4 2 4 7 2 6 4 7 match the post's own first question,
"How long will it take someone to decode this message?" (the poster's hint:
"seek the answer in the post").  With that crib and the rotor settings known,
the plugboard follows from bombe-style constraint propagation:
for every letter position i, the scrambler (rotors + reflector, no plugs) is a
fixed involution S_i, and the plugboard P must satisfy P(c_i) = S_i(P(p_i)).

Run:  python3 solve.py
"""
import itertools

A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ROTORS = {  # wiring, turnover letter(s)
    "I": ("EKMFLGDQVZNTOWYHXUSPAIBRCJ", "Q"),
    "II": ("AJDKSIRUXBLHWTMCQGZNPYFVOE", "E"),
    "III": ("BDFHJLCPRTXVZNYEIWGAKMUSQO", "V"),
    "IV": ("ESOVPZJAYQUIRHXLNFTGKDCMWB", "J"),
    "V": ("VZBRGITYUPSDNHLXAWMJQOFECK", "Z"),
}
REFLECTORS = {"B": "YRUHQSLDPXNGOKMIEBFZCWVJAT", "C": "FVPJIAOYEDRZXWGCTKUQSBNMHL"}

CIPHERTEXT = "PRD FVMN VTAG BV XQVJ NIULVSR VV OGJPZO OOPD QWQTXTT"
CRIB = "HOW LONG WILL IT TAKE SOMEONE TO DECODE THIS MESSAGE"
SETTINGS = dict(rotors=("III", "II", "V"), rings="JIW", positions="VCU", reflector="B")


def step(pos, notches):
    """Advance [left, middle, right] positions (0-25) one key press, with double stepping."""
    l, m, r = pos
    if A[m] in notches[1]:          # middle rotor at its notch: middle and left step
        l, m = (l + 1) % 26, (m + 1) % 26
    elif A[r] in notches[2]:        # right rotor at its notch: middle steps
        m = (m + 1) % 26
    r = (r + 1) % 26
    return [l, m, r]


def scrambler(rotors, rings, pos, reflector):
    """Permutation (list of 26 ints) for rotors+reflector at one rotor position, no plugboard."""
    wiring = [ROTORS[r][0] for r in rotors]
    fwd = [[A.index(c) for c in w] for w in wiring]
    inv = [[0] * 26 for _ in range(3)]
    for k in range(3):
        for i, o in enumerate(fwd[k]):
            inv[k][o] = i
    refl = [A.index(c) for c in REFLECTORS[reflector]]
    perm = []
    for x in range(26):
        for k in (2, 1, 0):
            sh = pos[k] - rings[k]
            x = (fwd[k][(x + sh) % 26] - sh) % 26
        x = refl[x]
        for k in (0, 1, 2):
            sh = pos[k] - rings[k]
            x = (inv[k][(x + sh) % 26] - sh) % 26
        perm.append(x)
    return perm


def scrambler_sequence(n, rotors, rings, positions, reflector):
    """Scrambler permutation and window letters for each of n letter key presses."""
    notches = [ROTORS[r][1] for r in rotors]
    pos = [A.index(c) for c in positions]
    rng = [A.index(c) for c in rings]
    out = []
    for _ in range(n):
        pos = step(pos, notches)
        out.append(("".join(A[p] for p in pos), scrambler(rotors, rng, pos, reflector)))
    return out


def plug_map(plugboard):
    pb = list(range(26))
    for pair in plugboard.upper().split():
        a, b = A.index(pair[0]), A.index(pair[1])
        pb[a], pb[b] = b, a
    return pb


def enigma(text, rotors, rings, positions, reflector="B", plugboard=""):
    """Encrypt/decrypt. Non-letters pass through and do not step the rotors (cryptii style)."""
    pb = plug_map(plugboard)
    n = sum(ch.upper() in A for ch in text)
    seq = iter(scrambler_sequence(n, rotors, rings, positions, reflector))
    out = []
    for ch in text:
        c = ch.upper()
        if c not in A:
            out.append(ch)
            continue
        _, s = next(seq)
        out.append(A[pb[s[pb[A.index(c)]]]])
    return "".join(out)


def self_test():
    # Standard published test vectors for Enigma I.
    assert enigma("AAAAA", ("I", "II", "III"), "AAA", "AAA") == "BDZGO"
    assert enigma("AAAAA", ("I", "II", "III"), "BBB", "AAA") == "EWTYX"
    # Double step: III II I? use the classic ADU -> ADV, AEW, BFX sequence with rotors I II III.
    seq = [w for w, _ in scrambler_sequence(3, ("I", "II", "III"), "AAA", "ADU", "B")]
    assert seq == ["ADV", "AEW", "BFX"], seq
    # Operation Barbarossa message (1941), rotors II IV V, rings B U L, start B L A,
    # plugs AV BS CG DL FU HZ IN KM OW RX; first 15 letters of the message.
    assert enigma("EDPUDNRGYSZRCXN", ("II", "IV", "V"), "BUL", "BLA", "B",
                  "AV BS CG DL FU HZ IN KM OW RX") == "AUFKLXABTEILUNG"


def solve_plugboard(ct, pt, rotors, rings, positions, reflector):
    """All plugboard involutions P with P(c_i) = S_i(P(p_i)) for every crib position.
    Returns list of dicts (partial maps: letters not forced by the crib are left out)."""
    c = [A.index(x) for x in ct if x in A]
    p = [A.index(x) for x in pt if x in A]
    assert len(c) == len(p)
    S = [s for _, s in scrambler_sequence(len(c), rotors, rings, positions, reflector)]
    # constraints as edges: letter a <-> letter b through scrambler S_i
    edges = [[] for _ in range(26)]
    for i, (pi, ci) in enumerate(zip(p, c)):
        edges[pi].append((ci, i))
        edges[ci].append((pi, i))

    def propagate(P, start):
        stack = list(start)
        while stack:
            a = stack.pop()
            for b, i in edges[a]:
                want = S[i][P[a]]           # P(b) must equal S_i(P(a))
                for x, y in ((b, want), (want, b)):
                    if P[x] is None:
                        if P[y] is not None and P[y] != x:
                            return False
                        P[x] = y
                        stack.append(x)
                    elif P[x] != y:
                        return False
                # keep the involution symmetric
        return True

    def assign(P, a, v):
        P = P[:]
        for x, y in ((a, v), (v, a)):
            if P[x] is None:
                P[x] = y
            elif P[x] != y:
                return None
        return P if propagate(P, [a, v]) else None

    sols = []

    def search(P):
        free = [x for x in range(26) if P[x] is None and edges[x]]
        if not free:
            sols.append(P)
            return
        a = max(free, key=lambda x: len(edges[x]))
        for v in range(26):
            Q = assign(P, a, v)
            if Q is not None:
                search(Q)

    search([None] * 26)
    return sols


def pairs_of(P):
    return " ".join(A[a] + A[b] for a, b in enumerate(P) if b is not None and a < b)


if __name__ == "__main__":
    self_test()
    print("self-tests passed")
    sols = solve_plugboard(CIPHERTEXT, CRIB, **SETTINGS)
    print(len(sols), "plugboards consistent with the crib")
    for P in sorted(sols, key=lambda P: sum(P[a] not in (None, a) for a in range(26)))[:20]:
        print(pairs_of(P))
