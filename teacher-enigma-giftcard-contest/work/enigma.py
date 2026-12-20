"""Small, verified Enigma I / M3 / M4 simulator (letters only; non-letters skipped).

Rotor wirings and notches from the standard tables (Crypto Museum).  Self-tests:
  I-II-III, UKW-B, rings AAA, start AAA:  AAAAA -> BDZGO
  I-II-III, UKW-B, rings BBB, start AAA:  AAAAA -> EWTYX
  reflectors are involutions; encryption is reciprocal.
"""
import string

A = string.ascii_uppercase
ROTORS = {
    "I": ("EKMFLGDQVZNTOWYHXUSPAIBRCJ", "Q"),
    "II": ("AJDKSIRUXBLHWTMCQGZNPYFVOE", "E"),
    "III": ("BDFHJLCPRTXVZNYEIWGAKMUSQO", "V"),
    "IV": ("ESOVPZJAYQUIRHXLNFTGKDCMWB", "J"),
    "V": ("VZBRGITYUPSDNHLXAWMJQOFECK", "Z"),
    "VI": ("JPGVOUMFYQBENHZRDKASXLICTW", "ZM"),
    "VII": ("NZJHGRCXMYSWBOUFAIVLPEKQDT", "ZM"),
    "VIII": ("FKQHTLXOCBJSPDZRAMEWNIUYGV", "ZM"),
    "Beta": ("LEYJVCNIXWPBQMDRTAKZGFUHOS", ""),
    "Gamma": ("FSOKANUERHMBTIYCWLQPZXVGJD", ""),
}
REFLECTORS = {
    "A": "EJMZALYXVBWFCRQUONTSPIKHGD",
    "B": "YRUHQSLDPXNGOKMIEBFZCWVJAT",
    "C": "FVPJIAOYEDRZXWGCTKUQSBNMHL",
    "B-thin": "ENKQAUYWJICOPBLMDXZVFTHRGS",
    "C-thin": "RDOBJNTKVEHMLFCWZAXGYIPSUQ",
}
for _k, _r in REFLECTORS.items():
    assert all(_r[ord(_r[i]) - 65] == A[i] for i in range(26)), _k


def _idx(x):
    if isinstance(x, int):
        return x % 26
    return A.index(x.upper())


class Enigma:
    def __init__(self, rotors=("I", "II", "III"), reflector="B", rings="AAA",
                 start="AAA", plugs="", fourth=None, fourth_ring="A", fourth_pos="A"):
        self.names = list(rotors)
        self.fw = [[A.index(c) for c in ROTORS[r][0]] for r in rotors]
        self.bw = []
        for f in self.fw:
            b = [0] * 26
            for i, o in enumerate(f):
                b[o] = i
            self.bw.append(b)
        self.notch = [[A.index(c) for c in ROTORS[r][1]] for r in rotors]
        self.refl = [A.index(c) for c in REFLECTORS[reflector]]
        self.rings = [_idx(c) for c in rings] if not isinstance(rings, (list, tuple)) else [_idx(c) for c in rings]
        self.pos = [_idx(c) for c in start] if not isinstance(start, (list, tuple)) else [_idx(c) for c in start]
        self.pb = list(range(26))
        for pair in plugs.upper().split():
            a, b = A.index(pair[0]), A.index(pair[1])
            assert self.pb[a] == a and self.pb[b] == b, "letter used twice in plugboard"
            self.pb[a], self.pb[b] = b, a
        self.fourth = None
        if fourth:
            f = [A.index(c) for c in ROTORS[fourth][0]]
            b = [0] * 26
            for i, o in enumerate(f):
                b[o] = i
            self.fourth = (f, b, _idx(fourth_ring), _idx(fourth_pos))

    def step(self):
        p = self.pos
        if p[1] in self.notch[1]:
            p[0] = (p[0] + 1) % 26
            p[1] = (p[1] + 1) % 26
        elif p[2] in self.notch[2]:
            p[1] = (p[1] + 1) % 26
        p[2] = (p[2] + 1) % 26

    def _through(self, x, f, s):
        return (f[(x + s) % 26] - s) % 26

    def enc_letter(self, c):
        self.step()
        x = self.pb[c]
        for j in (2, 1, 0):
            x = self._through(x, self.fw[j], self.pos[j] - self.rings[j])
        if self.fourth:
            f, b, r, p = self.fourth
            x = self._through(x, f, p - r)
            x = self.refl[x]
            x = self._through(x, b, p - r)
        else:
            x = self.refl[x]
        for j in (0, 1, 2):
            x = self._through(x, self.bw[j], self.pos[j] - self.rings[j])
        return self.pb[x]

    def run(self, text, keep=False):
        out = []
        for ch in text:
            u = ch.upper()
            if u in A:
                out.append(A[self.enc_letter(A.index(u))])
            elif keep:
                out.append(ch)
        return "".join(out)


def enigma(text, **kw):
    return Enigma(**kw).run(text)


if __name__ == "__main__":
    assert enigma("AAAAA") == "BDZGO"
    assert enigma("AAAAA", rings="BBB") == "EWTYX"
    # double-step check: I-II-III start ADU -> ADV, AEW, BFX
    e = Enigma(start="ADU")
    seen = []
    for _ in range(3):
        e.step()
        seen.append("".join(A[i] for i in e.pos))
    assert seen == ["ADV", "AEW", "BFX"], seen
    # M4 known vector: Beta, B-thin, rings AAAA pos AAAA with I-II-III ~= M3 UKW-B
    assert enigma("AAAAA", reflector="B-thin", fourth="Beta") == "BDZGO"
    import random
    for _ in range(200):
        ro = random.sample(["I", "II", "III", "IV", "V", "VI", "VII", "VIII"], 3)
        st = "".join(random.choice(A) for _ in range(3))
        rg = "".join(random.choice(A) for _ in range(3))
        pt = "".join(random.choice(A) for _ in range(60))
        ct = enigma(pt, rotors=ro, rings=rg, start=st, plugs="AB CD EF")
        assert enigma(ct, rotors=ro, rings=rg, start=st, plugs="AB CD EF") == pt
        assert all(a != b for a, b in zip(pt, ct))
    print("enigma.py self-tests OK")
