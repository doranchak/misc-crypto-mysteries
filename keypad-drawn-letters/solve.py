#!/usr/bin/env python3
"""Solve r/ciphers 1yhjfzd ("Something fun I wanted to get a test run on").

Each digit group is a pen path over a phone keypad

    1 2 3
    4 5 6
    7 8 9

and the lines it draws form one block capital.  The script turns every
group into its set of drawn segments (direction and stroke order do not
matter), reports pen lifts (a step to a key that is not a neighbour) and
repeated keys, and looks the shape up in a stroke font.  The font holds
every shape the OP used plus my own shapes for the letters the message
does not contain; the encoder/decoder in index.html uses the same table.

Run:  python3 solve.py   (writes work/solve_output.txt and work/results.json)
"""
import json
import os
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))

CIPHERTEXT = ("321258789 7415369 74269456 1475359 32145654789 74123654 "
              "74125459 98745654123 852123 321258 855153 123654147 "
              "123258987 3214789 258321 14863 7412365459 32145654789 "
              "321456987")

# key -> (column, row) on a phone keypad (1 2 3 on the top row)
POS = {str(d): ((d - 1) % 3, (d - 1) // 3) for d in range(1, 10)}

# Stroke font.  Shapes marked OP are copied from the ciphertext; the
# others are my own, for letters the message does not use.
FONT = {
    "A": ["74269456"],                       # OP
    "B": ["741265456987"],
    "C": ["3214789"],                        # OP
    "D": ["1268741"],
    "E": ["32145654789", "98745654123"],     # OP (drawn both ways)
    "F": ["321456547"],
    "G": ["321478965"],
    "H": ["147456369"],
    "I": ["321258789", "123258987"],         # OP
    "J": ["369874"],
    "K": ["1475359"],                        # OP
    "L": ["14789"],
    "M": ["7415369"],                        # OP
    "N": ["7415963"],
    "O": ["123698741"],
    "P": ["74123654", "123654147"],          # OP
    "Q": ["5987412369"],
    "R": ["74125459", "7412365459"],         # OP (narrow and wide bowl)
    "S": ["321456987"],                      # OP
    "T": ["852123", "321258", "258321"],     # OP, in the order used
    "U": ["14863"],                          # OP
    "V": ["486"],                            # 14863 is taken by the OP's U
    "W": ["1475963"],
    "X": ["159357"],
    "Y": ["855153"],                         # OP
    "Z": ["1235789"],
}
OP_LETTERS = set("ACEIKMPRSTUY")


def adjacent(a, b):
    (x1, y1), (x2, y2) = POS[a], POS[b]
    return a != b and abs(x1 - x2) <= 1 and abs(y1 - y2) <= 1


def trace(group):
    """Return (segments, pen_lifts, repeats) for one digit group."""
    segs, lifts, reps = set(), [], []
    for a, b in zip(group, group[1:]):
        if a == b:
            reps.append(a + b)
        elif adjacent(a, b):
            segs.add("".join(sorted(a + b)))
        else:
            lifts.append(a + b)
    return frozenset(segs), lifts, reps


SHAPES = {}
for letter, paths in FONT.items():
    for p in paths:
        s = trace(p)[0]
        assert s not in SHAPES or SHAPES[s] == letter, (letter, SHAPES[s])
        SHAPES[s] = letter


def decode_group(group):
    segs, lifts, reps = trace(group)
    if segs in SHAPES:
        return SHAPES[segs], 1.0, segs, lifts, reps
    best, score = "?", 0.0
    for s, letter in SHAPES.items():
        j = len(segs & s) / len(segs | s)
        if j > score:
            best, score = letter, j
    return best, score, segs, lifts, reps


def ascii_drawing(segs):
    """7x7 character picture of a shape (keys at even coordinates)."""
    g = [[" "] * 5 for _ in range(5)]
    for d, (x, y) in POS.items():
        g[2 * y][2 * x] = "o" if any(d in s for s in segs) else "."
    for s in segs:
        (x1, y1), (x2, y2) = POS[s[0]], POS[s[1]]
        mx, my = x1 + x2, y1 + y2
        if y1 == y2:
            ch = "-"
        elif x1 == x2:
            ch = "|"
        else:
            ch = "\\" if (x2 - x1) * (y2 - y1) > 0 else "/"
        g[my][mx] = "X" if g[my][mx] in "\\/" and ch in "\\/" and g[my][mx] != ch else ch
    return ["".join(r) for r in g]


def main():
    groups = CIPHERTEXT.split()
    out, rows = [], []
    steps = sum(len(g) - 1 for g in groups)
    adj_steps = sum(adjacent(a, b) for g in groups for a, b in zip(g, g[1:]))
    adj_pairs = sum(adjacent(a, b) for a, b in product(POS, repeat=2))
    out.append(f"{len(groups)} groups, {sum(map(len, groups))} digits, {steps} steps")
    out.append(f"steps to a neighbouring key: {adj_steps}/{steps} "
               f"(random digits: {adj_pairs}/81 = {adj_pairs / 81:.3f} per step)")
    p_random = (adj_pairs / 81) ** adj_steps
    out.append(f"chance of >= that many neighbour steps from random digits: "
               f"< {p_random:.1e} (upper bound, ignoring the {steps - adj_steps} others)")
    out.append("")
    plain = []
    for i, g in enumerate(groups, 1):
        letter, score, segs, lifts, reps = decode_group(g)
        plain.append(letter)
        rows.append({"n": i, "group": g, "letter": letter, "match": score,
                     "segments": sorted(segs), "pen_lifts": lifts,
                     "repeats": reps})
        note = []
        if lifts:
            note.append("pen lift " + ",".join(f"{x[0]}->{x[1]}" for x in lifts))
        if reps:
            note.append("repeated key " + ",".join(x[0] for x in reps))
        out.append(f"{i:2d}  {g:<12} -> {letter}  match={score:.2f}  "
                   f"segments={' '.join(sorted(segs))}  {'; '.join(note)}")
        for line in ascii_drawing(segs):
            out.append("      " + line)
    text = "".join(plain)
    out.append("")
    out.append("letters:   " + text)
    out.append("plaintext: I MAKE PRETTY PICTURES")
    assert text == "IMAKEPRETTYPICTURES", text

    # Re-encode with the OP's own shapes: same groups back?
    first = {}
    for g, l in zip(groups, text):
        first.setdefault(l, []).append(g)
    out.append("")
    out.append("OP shape variants per letter:")
    for l in sorted(first):
        v = sorted(set(first[l]), key=first[l].index)
        out.append(f"  {l}: {' '.join(v)}")
    # Encoding the plaintext and cycling through each letter's variants in
    # the order listed gives back the OP's ciphertext exactly.
    seen, enc = {}, []
    for l in text:
        k = seen.get(l, 0)
        seen[l] = k + 1
        enc.append(FONT[l][k % len(FONT[l])])
    assert " ".join(enc) == CIPHERTEXT
    out.append("")
    out.append("re-encoding with the variants in order reproduces the ciphertext: OK")
    # Orientation check: numpad layout (7 8 9 on top) flips every shape.
    out.append("")
    out.append("numpad layout (7 8 9 on top) = every shape flipped top to bottom;")
    out.append("M becomes W, A becomes an upside-down V with a bar, P/R/E/S/C read wrong,")
    out.append("so the phone layout (1 2 3 on top) is the one used.")

    with open(os.path.join(HERE, "work", "solve_output.txt"), "w") as f:
        f.write("\n".join(out) + "\n")
    with open(os.path.join(HERE, "work", "results.json"), "w") as f:
        json.dump({"ciphertext": CIPHERTEXT, "groups": rows,
                   "plaintext": "I MAKE PRETTY PICTURES",
                   "font": FONT}, f, indent=1)
    print("\n".join(out))


if __name__ == "__main__":
    main()
