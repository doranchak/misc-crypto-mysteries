"""Re-read the folded keyboard mash (lines 4-6) as if typed on other layouts.

Run: /opt/homebrew/bin/python3.11 -I layout_tests.py   (needs analysis.json)
Writes layout_tests.json.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(os.path.join(HERE, "analysis.json")))
mash = " / ".join(A["mash_plain"])

QWERTY = "qwertyuiop[]asdfghjkl;'zxcvbnm,./"
DVORAK = "',.pyfgcrl/=aoeuidhtns-;qjkxbmwvz"
COLEMAK = "qwfpgjluy;[]arstdhneio'zxcvbkm,./"
RUSSIAN = "йцукенгшщзхъфывапролджэячсмитьбю."
ROWS = ["1234567890-=", "qwertyuiop[]", "asdfghjkl;'", "zxcvbnm,./"]


def tr(s, src, dst):
    return "".join(dst[src.index(c)] if c in src else c for c in s)


def shift(s, d):
    out = []
    for c in s:
        for r in ROWS:
            if c in r:
                i = r.index(c) + d
                out.append(r[i] if 0 <= i < len(r) else "?")
                break
        else:
            out.append(c)
    return "".join(out)


res = {
    "qwerty": mash,
    "as Dvorak": tr(mash, QWERTY, DVORAK),
    "as Colemak": tr(mash, QWERTY, COLEMAK),
    "as Russian JCUKEN": tr(mash, QWERTY, RUSSIAN),
    "one key left": shift(mash, -1),
    "one key right": shift(mash, 1),
}
for k, v in res.items():
    print(f"{k:18s} {v}")
json.dump(res, open(os.path.join(HERE, "layout_tests.json"), "w"), ensure_ascii=False, indent=1)
