"""Closed-form decoder for coordinates-code/code.png (no search, no dictionary).

Letters A..Y (25 letters, J kept, Z dropped) fill a 5x5 grid column by column,
bottom to top, left to right:

    n = 0..24 (A=0 ... Y=24)
    x = -75 + 30 * (n // 5)
    y = -144 + 72 * (n %  5)

usage: python3 -I decode.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import LINES

def encode_letter(ch):
    n = ord(ch.upper()) - 65
    if not 0 <= n <= 24:
        raise ValueError(f'{ch!r} has no cell (alphabet is A-Y)')
    return (-75 + 30 * (n // 5), -144 + 72 * (n % 5))

DECODE = {encode_letter(chr(65 + n)): chr(65 + n) for n in range(25)}

if __name__ == '__main__':
    box = None
    for name, pts in LINES:
        if name[:2] != box:
            box = name[:2]; print(f'\nBox {box[1]}:', end=' ')
        print(''.join(DECODE[p] for p in pts), end=' ')
    print('\n')
    n = sum(len(p) for _, p in LINES)
    ok = sum(p in DECODE for _, pts in LINES for p in pts)
    print(f'{ok}/{n} pairs fall on the grid; {len(set(p for _, pts in LINES for p in pts))} distinct pairs used')
    # round trip: re-encode the plaintext and compare with the transcription
    for name, pts in LINES:
        word = ''.join(DECODE[p] for p in pts)
        assert [encode_letter(c) for c in word] == pts, name
    print('round-trip re-encoding matches the transcription exactly')
