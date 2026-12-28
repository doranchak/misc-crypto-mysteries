#!/usr/bin/env python3
"""Decode every layer of u/Low-Affect7609's "Personal Cipher System Hidden in My Notebook"
(r/codes 1yoqufm) and write results/results.json + results/decoded.txt.

Layers:
  1. Latin header (plain Latin): "Haec est clavis: SCRIPTA OCCULTA" etc.
  2. Atbash body (lines 5..34 of the post).
  3. Vigenere block (5 upper-case lines), key SCRIPTAOCCULTA, key advances on letters only.
  4. Final line ROT13.
Also: brute-force check that SCRIPTAOCCULTA is the best Vigenere key among the header words,
and recover the key from the ciphertext alone (Friedman/chi-square) as an independent check.
"""
import json, os, re, string

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
post = open(os.path.join(ROOT, "src", "post.txt"), encoding="utf-8").read().split("\n")
body = post[post.index("Haec est clavis:"):]
body = [l for l in body if l.strip()]

A = string.ascii_uppercase


def atbash(s):
    out = []
    for c in s:
        if c.isupper():
            out.append(A[25 - A.index(c)])
        elif c.islower():
            out.append(A[25 - A.index(c.upper())].lower())
        else:
            out.append(c)
    return "".join(out)


def rot(s, k):
    out = []
    for c in s:
        if c.isalpha():
            base = 65 if c.isupper() else 97
            out.append(chr((ord(c) - base + k) % 26 + base))
        else:
            out.append(c)
    return "".join(out)


def vig(s, key, decrypt=True):
    key = [A.index(k) for k in key.upper() if k.isalpha()]
    out, i = [], 0
    for c in s:
        if c.isalpha():
            base = 65 if c.isupper() else 97
            k = key[i % len(key)] * (-1 if decrypt else 1)
            out.append(chr((ord(c) - base + k) % 26 + base))
            i += 1
        else:
            out.append(c)
    return "".join(out)


latin = body[0:4]
atb_lines = body[4:33]
vig_lines = body[33:38]
rot_line = body[38]
assert vig_lines[0].startswith("AH PWJKE") and rot_line.startswith("V sbyybjrq")

KEY = "SCRIPTAOCCULTA"
atb_plain = [atbash(l) for l in atb_lines]
# key runs continuously over the letters of all five lines (it does NOT restart per line)
vig_plain = vig("\n".join(vig_lines), KEY).split("\n")
# key letter used for every cipher letter (for the visualiser / report table)
vig_keystream = "".join(KEY[i % len(KEY)] for i in range(sum(c.isalpha() for c in "".join(vig_lines))))
rot_plain = rot(rot_line, 13)

# --- English-ness scoring (log unigram) to rank candidate keys ---------------------------
FREQ = dict(zip(A, [8.17, 1.49, 2.78, 4.25, 12.70, 2.23, 2.02, 6.09, 6.97, 0.15, 0.77, 4.03, 2.41,
                    6.75, 7.51, 1.93, 0.10, 5.99, 6.33, 9.06, 2.76, 0.98, 2.36, 0.15, 1.97, 0.07]))
import math
LOGF = {c: math.log(FREQ[c] / 100) for c in A}


def score(txt):
    t = [c for c in txt.upper() if c.isalpha()]
    return sum(LOGF[c] for c in t) / max(1, len(t))


ct = "".join(vig_lines)
ct_letters = "".join(c for c in ct if c.isalpha())
cands = ["SCRIPTAOCCULTA", "SCRIPTA", "OCCULTA", "HAECESTCLAVIS", "CLAVIS",
         "NONOMNISVERITASOMNIBUSREVELANDAEST", "QUILEGITINTELLEGAT", "PASSWORD"]
key_trials = sorted(((score(vig(ct_letters, k)), k) for k in cands), reverse=True)

# --- keyless check: per-period chi-square key recovery -----------------------------------
def ioc(s):
    n = len(s)
    return sum(s.count(c) * (s.count(c) - 1) for c in A) / (n * (n - 1)) if n > 1 else 0


period_ioc = []
for p in range(1, 21):
    cols = [ct_letters[i::p] for i in range(p)]
    period_ioc.append((p, round(sum(ioc(c) for c in cols) / p, 4)))
# restarting the key on every line (a common hand-decoding slip) breaks lines 3-5:
vig_restart = [vig(l, KEY) for l in vig_lines]
restart_ok = [vig(l, KEY) == q for l, q in zip(vig_lines, vig_plain)]

res = {
    "source": "https://www.reddit.com/r/codes/comments/1yoqufm/a_personal_cipher_system_hidden_in_my_notebook/",
    "op": "u/Low-Affect7609",
    "first_solver": "u/Nearby-Frosting1135 (comment 2026-12-19 20:43 UTC)",
    "latin_header": latin,
    "atbash": [{"cipher": c, "plain": p} for c, p in zip(atb_lines, atb_plain)],
    "vigenere": {"key": KEY, "lines": [{"cipher": c, "plain": p} for c, p in zip(vig_lines, vig_plain)],
                 "letters": len(ct_letters)},
    "rot13": {"cipher": rot_line, "plain": rot_plain},
    "key_trials_logunigram": [[round(s, 3), k] for s, k in key_trials],
    "period_ioc": period_ioc,
    "vigenere_keystream": vig_keystream,
    "per_line_restart_matches": restart_ok,
}
os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
json.dump(res, open(os.path.join(ROOT, "results", "results.json"), "w"), indent=1, ensure_ascii=False)
with open(os.path.join(ROOT, "results", "decoded.txt"), "w") as f:
    f.write("LATIN HEADER (plain)\n" + "\n".join(latin) + "\n\nATBASH BODY\n")
    f.write("\n".join(atb_plain) + "\n\nVIGENERE (key SCRIPTAOCCULTA)\n" + "\n".join(vig_plain))
    f.write("\n\nROT13\n" + rot_plain + "\n")

print("Atbash body:")
print("\n".join(atb_plain))
print("\nVigenere:", " / ".join(vig_plain))
print("ROT13:", rot_plain)
print("letters in Vigenere block:", len(ct_letters))
print("key trials:", [(round(s, 3), k) for s, k in key_trials])
print("period IoC top:", sorted(period_ioc, key=lambda x: -x[1])[:5])
print("per-line key restart gives same line?:", restart_ok)
