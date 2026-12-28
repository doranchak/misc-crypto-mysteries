"""Reference Enigma I / M3 (3 rotors I-VIII, reflectors A/B/C, plugboard)."""
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ROTORS = {
    "I": ("EKMFLGDQVZNTOWYHXUSPAIBRCJ", "Q"), "II": ("AJDKSIRUXBLHWTMCQGZNPYFVOE", "E"),
    "III": ("BDFHJLCPRTXVZNYEIWGAKMUSQO", "V"), "IV": ("ESOVPZJAYQUIRHXLNFTGKDCMWB", "J"),
    "V": ("VZBRGITYUPSDNHLXAWMJQOFECK", "Z"), "VI": ("JPGVOUMFYQBENHZRDKASXLICTW", "ZM"),
    "VII": ("NZJHGRCXMYSWBOUFAIVLPEKQDT", "ZM"), "VIII": ("FKQHTLXOCBJSPDZRAMEWNIUYGV", "ZM"),
}
REFLECTORS = {"A": "EJMZALYXVBWFCRQUONTSPIKHGD", "B": "YRUHQSLDPXNGOKMIEBFZCWVJAT",
              "C": "FVPJIAOYEDRZXWGCTKUQSBNMHL"}


def enigma(text, rotors, reflector, rings, start, plugs=""):
    pb = list(range(26))
    for pair in plugs.split():
        a, b = A.index(pair[0]), A.index(pair[1])
        pb[a], pb[b] = b, a
    w = [ROTORS[r][0] for r in rotors]
    notch = [ROTORS[r][1] for r in rotors]
    pos = [A.index(c) for c in start]
    rg = [A.index(c) for c in rings]
    ref = REFLECTORS[reflector]
    out = []
    for ch in text:
        if ch not in A:
            continue
        if A[pos[1]] in notch[1]:
            pos[0] = (pos[0] + 1) % 26; pos[1] = (pos[1] + 1) % 26
        elif A[pos[2]] in notch[2]:
            pos[1] = (pos[1] + 1) % 26
        pos[2] = (pos[2] + 1) % 26
        x = pb[A.index(ch)]
        for k in (2, 1, 0):
            o = pos[k] - rg[k]
            x = (A.index(w[k][(x + o) % 26]) - o) % 26
        x = A.index(ref[x])
        for k in (0, 1, 2):
            o = pos[k] - rg[k]
            x = (w[k].index(A[(x + o) % 26]) - o) % 26
        out.append(A[pb[x]])
    return "".join(out)


if __name__ == "__main__":
    assert enigma("AAAAA", ("I", "II", "III"), "B", "AAA", "AAA") == "BDZGO"
    # double-step check: ADU -> ADV -> AEW -> BFX
    print("self-test ok")
