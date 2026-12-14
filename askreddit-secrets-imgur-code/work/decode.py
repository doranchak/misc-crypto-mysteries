#!/usr/bin/env python3
"""Decode the 'odds' note (i.imgur.com/Ge6lx.png) and verify the per-line Caesar shifts.

Transcription conventions (from the enlarged scan):
  '@'  = the crossed circle (Zodiac-style crosshair) in line 6, read as the letter O
  't'  = the lone lowercase t in line 7
  '2'  = the digit 2 in line 8 (no crossbar; the writer's Z always has one)
  '7'  = the digit 7 in line 7
Decryption shift for line i (0-based) is 13 + 2i (mod 26): 13,15,...,25,1,3 -- all odd ("odds").
Equivalently the writer ENCIPHERED with 13,11,9,...,1,-1,-3 (each line n-2).
"""
import json, math, sys, os, re

ROWS = [
    "ERFGVACRNPRURER",
    "LQECCLWZYYRSTVP",
    "FRCQBDVVAXYNJWM",
    "HOHTTVJRAVYLSHE",
    "RDIFWPXJPWNYKTW",
    "GHHCCORQJDQG@DW",
    "JTEJTJNVHSLOWt7",
    "ZKRNARGTQD2CQMJ",
    "ROLSXIQBBBBBBBK",
]

# English monogram frequencies (percent), standard table
EN = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ",
              [8.17, 1.49, 2.78, 4.25, 12.70, 2.23, 2.02, 6.09, 6.97, 0.15, 0.77, 4.03, 2.41,
               6.75, 7.51, 1.93, 0.10, 5.99, 6.33, 9.06, 2.76, 0.98, 2.36, 0.15, 1.97, 0.07]))


def shift_char(c, k, digits=False):
    if c == '@':
        c = 'O'
    if 'A' <= c <= 'Z':
        return chr((ord(c) - 65 + k) % 26 + 65)
    if 'a' <= c <= 'z':
        return chr((ord(c) - 97 + k) % 26 + 97)
    if digits and c.isdigit():
        # digits follow the SIGNED encipher shift: decrypt shift k (mod 26) <-> signed d in -12..13
        d = k if k <= 13 else k - 26
        return str((int(c) + d) % 10)
    return c


def decode(row, k, digits=False):
    return ''.join(shift_char(c, k, digits) for c in row)


WORDS = {}


def load_words(path):
    tot = 0
    for line in open(path):
        w, n = line.split('\t')
        WORDS[w.upper()] = int(n)
        tot += int(n)
    for w in WORDS:
        WORDS[w] = math.log(WORDS[w] / tot)


def segscore(text):
    """Best word segmentation log-prob (unknown chunks penalised by length)."""
    t = re.sub('[^A-Z]', '', text.upper())
    n = len(t)
    best = [0.0] + [-1e9] * n
    for i in range(1, n + 1):
        for j in range(max(0, i - 15), i):
            w = t[j:i]
            lp = WORDS.get(w, -14.0 - 3.0 * len(w))
            if best[j] + lp > best[i]:
                best[i] = best[j] + lp
    return best[n]


def logp(text):
    s = 0.0
    for c in text.upper():
        if c in EN:
            s += math.log(EN[c] / 100)
    return s


def main():
    out = {"rows": []}
    load_words(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'count_1w_top50k.txt'))
    for i, row in enumerate(ROWS):
        k = (13 + 2 * i) % 26
        scores = sorted(((segscore(decode(row, s)), s) for s in range(26)), reverse=True)
        mono = sorted(((logp(decode(row, s)), s) for s in range(26)), reverse=True)
        best, second = scores[0], scores[1]
        rank = [s for _, s in scores].index(k) + 1
        pt = decode(row, k)
        out["rows"].append({
            "line": i + 1, "cipher": row, "decrypt_shift": k, "encrypt_shift": (13 - 2 * i),
            "plain": pt, "rank_of_expected_shift_among_26": rank,
            "best_shift": best[1], "margin_nats_over_2nd": round(best[0] - second[0], 2),
            "monogram_rank": [s for _, s in mono].index(k) + 1,
        })
        print(f"line {i+1}: dec +{k:2d} (enc {13-2*i:+d})  rank={rank}  margin={best[0]-second[0]:6.2f}  {row} -> {pt}")
    # the imgur fragment under the two digit conventions
    frag = ROWS[6][10:]
    out["imgur_fragment_cipher"] = frag
    out["imgur_fragment_letters_only"] = decode(frag, 25)
    out["imgur_fragment_digits_too"] = decode(frag, 25, digits=True)
    print("line 7 tail", frag, "-> letters-only", out["imgur_fragment_letters_only"],
          "| digits shifted too", out["imgur_fragment_digits_too"])
    # line 8 digit under both conventions
    print("line 8 digit '2' -> letters-only '2' | digits shifted too ->", decode('2', 1, digits=True))
    out["line8_digit_if_shifted"] = decode('2', 1, digits=True)
    out["imgur_fragment_digit_plus25_mod10"] = frag[:4].translate({}) and decode(frag[:4], 25) + str((7 + 25) % 10)
    full = ''.join(r["plain"] for r in out["rows"])
    out["plaintext_run_together"] = full
    os.makedirs(sys.argv[1], exist_ok=True)
    with open(os.path.join(sys.argv[1], 'decode.json'), 'w') as f:
        json.dump(out, f, indent=1)


if __name__ == '__main__':
    main()


def joint_progression_test(outdir):
    """Score every arithmetic key schedule shift_i = a + b*i (26*26 = 676 schedules) on the whole note."""
    load_words(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'count_1w_top50k.txt'))
    res = []
    for a in range(26):
        for b in range(26):
            txt = ''.join(decode(r, (a + b * i) % 26) for i, r in enumerate(ROWS))
            res.append((segscore(txt), a, b))
    res.sort(reverse=True)
    top = [{"a": a, "b": b, "score": round(s, 2)} for s, a, b in res[:5]]
    print("joint schedule test: top 5", top)
    print("margin best vs 2nd:", round(res[0][0] - res[1][0], 2))
    # per-line competitors
    per = []
    for i, r in enumerate(ROWS):
        sc = sorted(((segscore(decode(r, s)), s) for s in range(26)), reverse=True)[:2]
        per.append({"line": i + 1, "top2": [(s, round(v, 1)) for v, s in sc]})
    with open(os.path.join(outdir, 'schedule_test.json'), 'w') as f:
        json.dump({"top5": top, "margin": round(res[0][0] - res[1][0], 2), "per_line_top2": per}, f, indent=1)
    for p in per:
        print(p)


if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[2] == 'joint':
    joint_progression_test(sys.argv[1])
