#!/usr/bin/env python3
"""Bit-regrouping scan and key-search negatives, each with a shuffled-text null control.

Usage: python3 -I work/repost-1ymlpbx/scan_and_controls.py results/repost-1ymlpbx/results.json results/repost-1ymlpbx

1. Bit-regroup scan: 2 alphabets x 2 bit orders x 8 bit offsets; count printable
   ASCII bytes. Control: 300 random shuffles of the same 94 symbols through the
   same 32 settings (best setting per shuffle).
2. Repeating-key XOR and Vigenere (mod 128) on the 7-bit values, periods 1-24,
   each column keyed to maximise an English letter-frequency score. Control:
   30 shuffles of the same symbols. Only scores and keys are printed.
"""
import json
import random
import sys
from pathlib import Path

EN = {  # English letter frequencies (%), plus space
    'a': 8.2, 'b': 1.5, 'c': 2.8, 'd': 4.3, 'e': 12.7, 'f': 2.2, 'g': 2.0, 'h': 6.1, 'i': 7.0,
    'j': 0.15, 'k': 0.77, 'l': 4.0, 'm': 2.4, 'n': 6.7, 'o': 7.5, 'p': 1.9, 'q': 0.1, 'r': 6.0,
    's': 6.3, 't': 9.1, 'u': 2.8, 'v': 1.0, 'w': 2.4, 'x': 0.15, 'y': 2.0, 'z': 0.07}


def byte_score(b):
    c = chr(b)
    if c == " ":
        return 1.2
    if c.lower() in EN:
        return 0.2 + EN[c.lower()] / 10
    if 32 <= b < 127:
        return 0.0
    return -2.0


def vals_alpha_space(chars):
    """Alternative alphabet: ' '..'~' = 0..94, then U+0100.. = 95.."""
    out = []
    for c in chars:
        o = ord(c)
        out.append(o - 32 if o < 0x80 else (95 + o - 0x100) % 128)
    return out


def regroup(vals, msb, offset):
    bits = "".join((f"{v:07b}" if msb else f"{v:07b}"[::-1]) for v in vals)[offset:]
    n = len(bits) // 8
    if msb:
        return bytes(int(bits[8 * i:8 * i + 8], 2) for i in range(n))
    return bytes(int(bits[8 * i:8 * i + 8][::-1], 2) for i in range(n))


def scan(chars, lift_vals):
    rows = []
    for aname, vals in (("lift-256", lift_vals), ("space=0", vals_alpha_space(chars))):
        for msb in (True, False):
            for off in range(8):
                b = regroup(vals, msb, off)
                rows.append((aname, "MSB" if msb else "LSB", off, sum(32 <= x < 127 for x in b), len(b)))
    return rows


def keyed_score(vals, period, mode):
    total, key = 0.0, []
    for col in range(period):
        colv = vals[col::period]
        best = max(range(128), key=lambda k: sum(byte_score((v ^ k) if mode == "xor" else (v - k) % 128) for v in colv))
        key.append(best)
        total += sum(byte_score((v ^ best) if mode == "xor" else (v - best) % 128) for v in colv)
    return total / len(vals), key


def main():
    res = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = Path(sys.argv[2])
    chars = list(res["ciphertext"])
    vals = res["values"]
    rnd = random.Random(20261216)

    # 1. bit regroup scan
    lines = ["alphabet  order  offset  printable/bytes"]
    rows = scan(chars, vals)
    for r in rows:
        lines.append(f"{r[0]:9} {r[1]:5} {r[2]:6}  {r[3]:3}/{r[4]}")
    best_ctrl = []
    for _ in range(300):
        idx = list(range(len(chars)))
        rnd.shuffle(idx)
        sc = [chars[i] for i in idx]
        sv = [vals[i] for i in idx]
        best_ctrl.append(max(r[3] for r in scan(sc, sv)))
    best_ctrl.sort()
    lines.append("")
    lines.append(f"null control (300 shuffles, best of 32 settings each): min {best_ctrl[0]}, "
                 f"median {best_ctrl[150]}, max {best_ctrl[-1]} printable bytes")
    real_best = max(rows, key=lambda r: r[3])
    lines.append(f"real best: {real_best}")
    (out / "bit_regroup_scan.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[-3:]))

    # 2. keyed negatives
    lines = ["period  mode  real_score  control_mean  control_max  key(real)"]
    ctrls = []
    for _ in range(30):
        sv = vals[:]
        rnd.shuffle(sv)
        ctrls.append(sv)
    for period in range(1, 25):
        for mode in ("xor", "vig"):
            s, key = keyed_score(vals, period, mode)
            cs = [keyed_score(c, period, mode)[0] for c in ctrls]
            lines.append(f"{period:6}  {mode:4}  {s:10.3f}  {sum(cs) / len(cs):12.3f}  {max(cs):11.3f}  {key}")
    lines.append("")
    lines.append("score = mean per-character English score of the best per-column key "
                 "(space 1.2, letters 0.2+freq/10, other printable 0, non-printable -2); "
                 "the true plaintext scores " + f"{sum(byte_score(b) for b in res['plaintext'].encode()) / len(res['plaintext']):.3f} per byte")
    (out / "negative_xor_vigenere.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:1] + [l for l in lines[1:] if l.split() and l.split()[0] in ("1", "8", "16", "24")] + lines[-1:]))


if __name__ == "__main__":
    main()
