#!/usr/bin/env python3
"""Reproduce both decodes of the r/codes "Code for my discord group" post.

Part 1 (numbers.txt): each number is a 32-bit big-endian signed integer whose
4 bytes are ASCII Morse code.  The Morse spells hex digits; the hex is ASCII.

Part 2 (binary.txt, the "hint"): 8-bit ASCII gives an uppercase ciphertext.
Undo a Vigenere cipher (key SECRETS, key advances on letters only), then run
an Enigma: rotors I, I, I (rotor I in all three slots), positions 1 1 1,
rings 1 1 1, reflector UKW B, plugboard bq cr di ej kw mt os px uz gh.

Run:  python3 solve.py
"""
import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

MORSE = {
    "-----": "0", ".----": "1", "..---": "2", "...--": "3", "....-": "4",
    ".....": "5", "-....": "6", "--...": "7", "---..": "8", "----.": "9",
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F",
}

ROTORS = {  # wiring, turnover letters
    "I": ("EKMFLGDQVZNTOWYHXUSPAIBRCJ", "Q"),
    "II": ("AJDKSIRUXBLHWTMCQGZNPYFVOE", "E"),
    "III": ("BDFHJLCPRTXVZNYEIWGAKMUSQO", "V"),
    "IV": ("ESOVPZJAYQUIRHXLNFTGKDCMWB", "J"),
    "V": ("VZBRGITYUPSDNHLXAWMJQOFECK", "Z"),
    "VI": ("JPGVOUMFYQBENHZRDKASXLICTW", "ZM"),
    "VII": ("NZJHGRCXMYSWBOUFAIVLPEKQDT", "ZM"),
    "VIII": ("FKQHTLXOCBJSPDZRAMEWNIUYGV", "ZM"),
}
REFLECTORS = {"B": "YRUHQSLDPXNGOKMIEBFZCWVJAT", "C": "FVPJIAOYEDRZXWGCTKUQSBNMHL"}


def enigma(text, rotors, positions=(1, 1, 1), rings=(1, 1, 1), reflector="B", plugboard=""):
    """Enigma I / M3 with double stepping.  Positions and rings are 1-based, as on cryptii.
    Non-letters pass through and do not step the rotors."""
    pb = {c: c for c in A}
    for pair in plugboard.upper().split():
        pb[pair[0]], pb[pair[1]] = pair[1], pair[0]
    wiring = [ROTORS[r][0] for r in rotors]
    notch = [ROTORS[r][1] for r in rotors]
    inverse = ["".join(A[w.index(c)] for c in A) for w in wiring]
    pos = [p - 1 for p in positions]
    ring = [r - 1 for r in rings]
    out = []
    for ch in text:
        c = ch.upper()
        if c not in A:
            out.append(ch)
            continue
        if A[pos[1]] in notch[1]:  # middle rotor at its notch: double step
            pos[0] = (pos[0] + 1) % 26
            pos[1] = (pos[1] + 1) % 26
        elif A[pos[2]] in notch[2]:
            pos[1] = (pos[1] + 1) % 26
        pos[2] = (pos[2] + 1) % 26
        x = A.index(pb[c])
        for i in (2, 1, 0):
            s = (pos[i] - ring[i]) % 26
            x = (A.index(wiring[i][(x + s) % 26]) - s) % 26
        x = A.index(REFLECTORS[reflector][x])
        for i in (0, 1, 2):
            s = (pos[i] - ring[i]) % 26
            x = (A.index(inverse[i][(x + s) % 26]) - s) % 26
        out.append(pb[A[x]])
    return "".join(out)


def vigenere(text, key, decrypt):
    """Classic Vigenere; the key advances on letters only."""
    out, j = [], 0
    for ch in text:
        if ch in A:
            k = A.index(key[j % len(key)])
            out.append(A[(A.index(ch) + (-k if decrypt else k)) % 26])
            j += 1
        else:
            out.append(ch)
    return "".join(out)


def part1():
    nums = open(os.path.join(HERE, "numbers.txt")).read().split()
    raw = b"".join(struct.pack(">i", int(n)) for n in nums).rstrip(b"\0").decode("ascii")
    hex_digits = "".join(MORSE[sym] for sym in raw.replace("/", " ").split())
    text = bytes.fromhex(hex_digits).decode("ascii")
    print("Part 1: %d integers" % len(nums))
    print("  bytes as ASCII :", raw)
    print("  Morse -> hex   :", " ".join(hex_digits[i:i + 2] for i in range(0, len(hex_digits), 2)))
    print("  hex -> ASCII   :", text)
    assert text == "message Banshee#9142"
    return text


def part2():
    bits = open(os.path.join(HERE, "binary.txt")).read().split()
    ct = "".join(chr(int(b, 2)) for b in bits)
    mid = vigenere(ct, "SECRETS", decrypt=True)
    pt = enigma(mid, ("I", "I", "I"), (1, 1, 1), (1, 1, 1), "B", "bq cr di ej kw mt os px uz gh")
    print("\nPart 2 (hint): %d bytes" % len(bits))
    print("  binary -> ASCII     :", ct)
    print("  Vigenere -SECRETS   :", mid)
    print("  Enigma I,I,I / UKW B:", pt)
    assert pt.startswith("THE KNIGHT TRIALS WILL CONTAIN JE'DAII LORE")
    # Round trip: plaintext -> Enigma -> Vigenere +SECRETS reproduces the posted ciphertext.
    again = vigenere(enigma(pt, ("I", "I", "I"), plugboard="bq cr di ej kw mt os px uz gh"), "SECRETS", decrypt=False)
    assert again == ct
    # The stated settings read as rotors I, II, III do not decrypt it, with or without the Vigenere step.
    assert not enigma(mid, ("I", "II", "III"), plugboard="bq cr di ej kw mt os px uz gh").startswith("THE")
    print("  round trip OK; Enigma never maps a letter to itself:",
          all(a != b for a, b in zip(mid, pt) if a in A))
    return pt


if __name__ == "__main__":
    # Standard Enigma test vector: rotors I-II-III, AAA, UKW B, no plugs: AAAAA -> BDZGO
    assert enigma("AAAAA", ("I", "II", "III")) == "BDZGO"
    part1()
    part2()
