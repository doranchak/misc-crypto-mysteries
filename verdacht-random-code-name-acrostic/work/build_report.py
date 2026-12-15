"""Build ../index.html (the report) and thumb_panel.html from ../results/*.  Paths relative to this file.

Run after decode.py and further_layers.py:  python3 build_report.py
"""
import html
import json
import os
import re
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
RES = os.path.join(ROOT, "results")

L = json.load(open(os.path.join(RES, "layers.json")))
B64 = L["base64"]
BIN = L["binary_text"]
TXT = L["bytes_text"]
NAMES = [n["name"] for n in L["names"]]
PT = L["plaintext"]
decode_txt = open(os.path.join(RES, "decode.txt")).read()
further_txt = open(os.path.join(RES, "further_layers.txt")).read()
scan_path = os.path.join(RES, "phrase_scan_summary.txt")
scan_txt = open(scan_path).read() if os.path.exists(scan_path) else "(scan summary missing)"

esc = html.escape


def show(ch):
    return {"\x1c": "[1C]", "\x1d": "[1D]", " ": "(space)"}.get(ch, ch)


# ---- key table: character <-> 8-bit group <-> 12-char Base64 block ----
blocks = [B64[12 * i:12 * i + 12] for i in range(len(TXT))]
groups = BIN.split(" ")
cnt = Counter(TXT)
first = {}
for i, ch in enumerate(TXT):
    first.setdefault(ch, i)
rows = []
for ch in sorted(cnt, key=ord):
    i = first[ch]
    blk = blocks[i] if ch != "." else B64[12 * i:12 * i + 12]
    note = ""
    if ch == "\x1c":
        note = "low byte of U+201C “"
    elif ch == "\x1d":
        note = "low byte of U+201D ”"
    elif ch == ".":
        note = "last character: no trailing space, so block ends “TA=” (with a space it would be MDAxMDExMTAg)"
    rows.append(f"<tr><td class='mono big'>{esc(show(ch))}</td><td class='mono'>0x{ord(ch):02X}</td>"
                f"<td class='mono'>{groups[i]}</td><td class='mono'>{blk}</td><td>{cnt[ch]}</td>"
                f"<td class='l'>{esc(note)}</td></tr>")
KEYROWS = "\n".join(rows)

# ---- acrostic tables ----
words = ["People", "disappear", "my", "father", "said", "that", "day"]
pos_rows = []
k = 0
for w in words:
    for j, c in enumerate(w):
        nm = NAMES[k]
        pos_rows.append(f"<tr><td>{k + 1}</td><td class='l'><b>{esc(nm[0])}</b>{esc(nm[1:])}</td>"
                        f"<td class='mono big'>{c.upper()}</td><td class='l'>{esc(w)}{'' if j else ' (word start)'}</td></tr>")
        k += 1
POSROWS = "\n".join(pos_rows)
by_letter = defaultdict(list)
for nm in NAMES:
    by_letter[nm[0]].append(nm)
LETROWS = "\n".join(
    f"<tr><td class='mono big'>{c}</td><td>{len(by_letter[c])}</td><td class='l'>{esc(', '.join(by_letter[c]))}</td></tr>"
    for c in sorted(by_letter))
unused = "".join(c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if c not in by_letter)

# Base64 alphabet table (RFC 4648)
ALPH = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
used64 = set(B64.rstrip("="))
b64cells = []
for r in range(4):
    cells = "".join(
        f"<td class='mono{' used' if ALPH[16 * r + c] in used64 else ''}'>{ALPH[16 * r + c]}<span>{16 * r + c}</span></td>"
        for c in range(16))
    b64cells.append(f"<tr>{cells}</tr>")
B64TAB = "\n".join(b64cells)
USED64 = "".join(sorted(used64, key=ALPH.index))

files = []
for d in ["", "img", "src", "work", "results"]:
    p = os.path.join(ROOT, d)
    for fn in sorted(os.listdir(p)):
        fp = os.path.join(p, fn)
        if os.path.isfile(fp) and not fn.startswith("."):
            rel = (d + "/" if d else "") + fn
            files.append(f"<li><a href='{rel}'>{rel}</a> <span class='muted'>({os.path.getsize(fp):,} bytes)</span></li>")
FILES = "\n".join(files)

template = open(os.path.join(HERE, "report_template.html"), encoding="utf-8").read()
out = (template.replace("@@B64@@", B64)
       .replace("@@NAMES_JSON@@", json.dumps(NAMES))
       .replace("@@KEYROWS@@", KEYROWS)
       .replace("@@POSROWS@@", POSROWS)
       .replace("@@LETROWS@@", LETROWS)
       .replace("@@UNUSED@@", unused)
       .replace("@@B64TAB@@", B64TAB)
       .replace("@@USED64@@", USED64)
       .replace("@@NUSED64@@", str(len(used64)))
       .replace("@@DECODE_TXT@@", esc(decode_txt))
       .replace("@@FURTHER_TXT@@", esc(further_txt))
       .replace("@@SCAN_TXT@@", esc(scan_txt))
       .replace("@@BIN_HEAD@@", esc(BIN[:9 * 16]))
       .replace("@@FILES@@", FILES))
assert "{{" not in out and "{%" not in out, "Liquid-unsafe sequence in output"
assert "@@" not in out, "unfilled placeholder"
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(out)
print("index.html", len(out), "bytes")

# thumbnail panel
names_html = " ".join(f"<span class='n'><b>{esc(n[0])}</b>{esc(n[1:])}</span>" for n in NAMES)
names_html = names_html.replace("<span class='n'><b>R</b>oxanne</span>", "<span class='n'><b>R</b>oxanne</span>,”")
thumb = open(os.path.join(HERE, "thumb_template.html"), encoding="utf-8").read()
thumb = (thumb.replace("@@B64HEAD@@", B64[:158]).replace("@@BINHEAD@@", BIN[:9 * 21])
         .replace("@@NAMES@@", "“" + names_html + "."))
open(os.path.join(HERE, "thumb_panel.html"), "w", encoding="utf-8").write(thumb)
print("thumb_panel.html written")
