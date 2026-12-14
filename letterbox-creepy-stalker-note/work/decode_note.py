#!/usr/bin/env python3
"""Decode the red-ink hex note from imgur album VfH45 (image 5JyEr5H).

Layer 1: 19 hex byte pairs -> ASCII.
Layer 2: Caesar shift +1 on letters (the note was enciphered with -1 / ROT25).
Also prints every Caesar shift, the digit-shift variants and the 46/4b
reading alternatives that were argued about in the 2013 thread.

Run:  /opt/homebrew/bin/python3.11 -I work/decode_note.py > results/decode_note.txt
"""

ROWS = [
    ["53", "48", "4d", "58", "54"],
    ["51", "4b", "2e", "42", "4e"],
    ["4c", "2f", "4d", "47", "4b"],   # last cell: written "4b" (some read "46")
    ["35", "4a", "33", "30"],
]


def hex_to_ascii(pairs):
    return "".join(chr(int(p, 16)) for p in pairs)


def caesar(s, k, digits=False):
    out = []
    for ch in s:
        if "A" <= ch <= "Z":
            out.append(chr((ord(ch) - 65 + k) % 26 + 65))
        elif "a" <= ch <= "z":
            out.append(chr((ord(ch) - 97 + k) % 26 + 97))
        elif digits and ch.isdigit():
            out.append(chr((ord(ch) - 48 + k) % 10 + 48))
        else:
            out.append(ch)
    return "".join(out)


def main():
    pairs = [p for r in ROWS for p in r]
    print("hex pairs (%d):" % len(pairs), " ".join(pairs))
    layer1 = hex_to_ascii(pairs)
    print("layer 1 (ASCII):", layer1)
    print()
    print("all 26 Caesar shifts of the letters (digits and . / untouched):")
    for k in range(26):
        t = caesar(layer1, k)
        flag = "  <== " if t.upper().startswith("TINYURL.COM/") else ""
        print("  +%2d  %s%s" % (k, t, flag))
    print()
    plain = caesar(layer1, 1)
    print("PLAINTEXT (letters +1, digits unchanged):", plain, "->", plain.lower())
    print("variant (digits +1 too):              ", caesar(layer1, 1, digits=True).lower())
    minus = "".join(str((int(c) - 1) % 10) if c.isdigit() else c for c in plain.lower())
    print("variant (digits -1):                  ", minus)
    alt = pairs[:]
    alt[14] = "46"
    a1 = hex_to_ascii(alt)
    print("misreading 4b as 46:", a1, "->", caesar(a1, 1).lower())
    print()
    # ASCII sanity: every pair is printable, letters are all upper case
    print("all bytes printable ASCII:", all(0x20 <= int(p, 16) < 0x7F for p in pairs))
    print("byte classes:", "".join("U" if c.isupper() else "d" if c.isdigit() else "p" for c in layer1))


if __name__ == "__main__":
    main()
