"""Decode the MOD-L challenge image and verify its CRC.

Run: /opt/homebrew/bin/python3.11 -I work/decode.py   (after work/extract.py)
Writes results/challenge_decode.txt
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modl import ROOT, check, crc16_ccitt_false, frame, from_digits, to_digits, transcription  # noqa: E402

t = transcription()
d = t["challenge"]["levels"]
bs = from_digits(d)
pl, ok = check(bs)
lines = []
lines.append("Challenge image (r/ciphers 1ymspol, r/Steganography 1ymsne6, linked from r/codes 1ymuzoe)")
lines.append(f"vertices: {t['challenge']['n_vertices']} (4 marker spikes at E/S/W/N, 44 data vertices)")
lines.append(f"radius levels (px): {t['challenge']['radius_levels']}  marker radius: {t['challenge']['marker_radius']}")
lines.append("digits, clockwise from East (marker after every 11):")
for q in range(4):
    lines.append("  " + " ".join(map(str, d[11 * q:11 * q + 11])))
lines.append("")
lines.append("byte  digits   hex  char")
for i in range(len(bs)):
    ch = chr(bs[i]) if 32 <= bs[i] < 127 else "."
    lines.append(f"{i:4d}  {''.join(map(str, d[4*i:4*i+4]))}     {bs[i]:02X}   {ch!r}")
lines.append("")
lines.append(f"payload: {pl!r}")
lines.append(f"trailer: {bs[-2:]!r} = 0x{bs[-2:].hex().upper()}")
lines.append(f"CRC-16/CCITT-FALSE({pl!r}) = 0x{crc16_ccitt_false(pl):04X} -> {'MATCH' if ok else 'mismatch'}")
lines.append(f"round trip: frame('NICE TRY.') digits == image digits -> {to_digits(frame('NICE TRY.')) == d}")
txt = "\n".join(lines)
print(txt)
with open(os.path.join(ROOT, "results", "challenge_decode.txt"), "w") as f:
    f.write(txt + "\n")
