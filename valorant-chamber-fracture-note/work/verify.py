"""Decipher the Chamber note with the recovered key and write results.json."""
import json, os, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
LINES = ["Ugzxeifxnsdhmurfr", "Gxaiitsomzmghfen"]   # as written on the note
KEY_PHRASE = "C'est simple comme bonjour"


def letters(s):
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s.upper() if "A" <= c <= "Z")


def vigenere(text, key, sign):
    k = [ord(c) - 65 for c in letters(key)]
    out, j = [], 0
    for ch in text:
        if ch.isalpha():
            base = 65 if ch.isupper() else 97
            out.append(chr(base + (ord(ch) - base + sign * k[j % len(k)]) % 26))
            j += 1
        else:
            out.append(ch)
    return "".join(out)


ct = "".join(LINES).upper()
key = letters(KEY_PHRASE)
pt = vigenere(ct, key, -1)
assert pt == "SCHEMATICOBTAINEDTOMORROWTHEUSUAL", pt
assert vigenere(pt, key, +1) == ct
alt = vigenere(ct.replace("GXAIIT", "GXAUIT"), key, -1)   # the other possible reading of line 2

rows = []
for i, c in enumerate(ct):
    kk = key[i % len(key)]
    rows.append({"i": i, "line": 1 if i < len(LINES[0]) else 2, "cipher": c, "key": kk,
                 "key_index": i % len(key), "key_reused": i >= len(key), "plain": pt[i],
                 "arith": f"{c}({ord(c)-65}) - {kk}({ord(kk)-65}) = {pt[i]}({ord(pt[i])-65}) mod 26"})

res = {
    "source": "https://www.reddit.com/r/codes/comments/qljlug/im_completely_stumped_on_this_code_please_help/",
    "poster": "u/smurfkipz",
    "ciphertext_lines": LINES,
    "cipher": "Vigenère (P = C - K mod 26), key repeats every 22 letters",
    "key_phrase": KEY_PHRASE,
    "key": key,
    "key_length": len(key),
    "plaintext": pt,
    "plaintext_spaced": "SCHEMATIC OBTAINED. TOMORROW, THE USUAL.",
    "line2_reading_check": {"Gxaiit (used)": pt, "Gxauit (rejected)": alt},
    "letters": rows,
}
json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=1, ensure_ascii=False)
print(pt)
print("u-reading would give:", alt)
