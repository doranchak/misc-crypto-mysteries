#!/usr/bin/env python3
"""Build ../index.html from ../results/results.json (run work/solve.py first)."""
import json, os, html, string

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
R = json.load(open(os.path.join(ROOT, "results", "results.json"), encoding="utf-8"))
A = string.ascii_uppercase
E = html.escape

LATIN_TR = {
    "Haec est clavis:": "This is the key:",
    "SCRIPTA OCCULTA": "\u201cHidden writings\u201d / \u201csecret scripts\u201d \u2014 the Vigen\u00e8re key",
    "Non omnis veritas omnibus revelanda est": "Not every truth is to be revealed to everyone.",
    "Qui legit, intellegat": "Let the one who reads understand. (Vulgate, Matthew 24:15 / Mark 13:14)",
}
TYPOS = {"CAEASR": "Caesar", "unliss": "unless", "sart": "smart", "couurse": "course"}

# ---------- transcription rows ----------
rows = []
for l in R["latin_header"]:
    rows.append(("Latin (plain)", l, l, LATIN_TR.get(l, "")))
for d in R["atbash"]:
    note = ", ".join(f"{k} = {v} (OP typo)" for k, v in TYPOS.items() if k in d["plain"])
    rows.append(("Atbash", d["cipher"], d["plain"], note))
vig_note = ["key from letter 1: SCRIPTAOCCULTA", "key continues (letter 15)",
            "key continues at T (letter 27) \u2014 restarting per line fails here", "", ""]
for d, n in zip(R["vigenere"]["lines"], vig_note):
    rows.append(("Vigen\u00e8re", d["cipher"], d["plain"], n))
rows.append(("ROT13 (Caesar 13)", R["rot13"]["cipher"], R["rot13"]["plain"], ""))

LAYERS = ["Latin (plain)", "Atbash", "Vigen\u00e8re", "ROT13 (Caesar 13)"]
tr_html = "\n".join(
    f'<tr class="ly{LAYERS.index(lay)}"><td class="lay">{E(lay)}</td><td class="mono">{E(c)}</td>'
    f'<td class="mono pt">{E(p)}</td><td class="nt">{E(n)}</td></tr>'
    for lay, c, p, n in rows)

# ---------- key tables ----------
atb_tbl = "<tr><th>cipher</th>" + "".join(f"<td>{c}</td>" for c in A) + "</tr><tr><th>plain</th>" + \
          "".join(f"<td><b>{A[25 - i]}</b></td>" for i in range(26)) + "</tr>"
rot_tbl = "<tr><th>cipher</th>" + "".join(f"<td>{c}</td>" for c in A) + "</tr><tr><th>plain</th>" + \
          "".join(f"<td><b>{A[(i + 13) % 26]}</b></td>" for i in range(26)) + "</tr>"
KEY = R["vigenere"]["key"]
keyrows = []
for pos, k in enumerate(KEY):
    s = A.index(k)
    keyrows.append(f"<tr><td>{pos + 1}</td><td><b>{k}</b></td><td>+{s}</td>"
                   + "".join(f"<td>{A[(i + s) % 26]}</td>" for i in range(26)) + "</tr>")
vig_alpha = "\n".join(keyrows)
# per-letter table
ks = R["vigenere_keystream"]
ct = "".join(c for d in R["vigenere"]["lines"] for c in d["cipher"] if c.isalpha())
pt = "".join(c for d in R["vigenere"]["lines"] for c in d["plain"] if c.isalpha())
per = []
for i in range(0, len(ct), 25):
    seg = range(i, min(i + 25, len(ct)))
    per.append("<tr><th>#</th>" + "".join(f"<td class='s'>{j + 1}</td>" for j in seg) + "</tr>"
               "<tr><th>cipher</th>" + "".join(f"<td>{ct[j]}</td>" for j in seg) + "</tr>"
               "<tr><th>key</th>" + "".join(f"<td class='k'>{ks[j]}</td>" for j in seg) + "</tr>"
               "<tr><th>plain</th>" + "".join(f"<td class='p'>{pt[j]}</td>" for j in seg) + "</tr>")
per_html = "\n".join(f"<table class='kt per'>{t}</table>" for t in per)

trials = "\n".join(f"<tr{' class=hit' if k == KEY else ''}><td class='mono'>{k}</td><td>{s}</td></tr>"
                   for s, k in R["key_trials_logunigram"])
ioc_rows = "".join(f"<tr{' class=hit' if p == 14 else ''}><td>{p}</td><td>{v}</td></tr>"
                   for p, v in R["period_ioc"])
ioc_max = max(v for _, v in R["period_ioc"])
ioc_bars = "".join(
    f"<div class='bar{' hb' if p == 14 else ''}' title='period {p}: {v}'><div style='height:{max(3, (v - 0.03) / (ioc_max - 0.03) * 100):.0f}%'></div><span>{p}</span><em>{v:.3f}</em></div>"
    for p, v in R["period_ioc"])

DATA = {
    "atbash": R["atbash"],
    "vig": R["vigenere"]["lines"],
    "key": KEY,
    "rot": R["rot13"],
}

page = open(os.path.join(HERE, "report_template.html"), encoding="utf-8").read()
for k, v in {
    "%%TRANSCRIPTION%%": tr_html, "%%ATBTBL%%": atb_tbl, "%%ROTTBL%%": rot_tbl, "%%VIGALPHA%%": vig_alpha,
    "%%PERLETTER%%": per_html, "%%TRIALS%%": trials, "%%IOCROWS%%": ioc_rows, "%%IOCBARS%%": ioc_bars,
    "%%DATA%%": json.dumps(DATA, ensure_ascii=False).replace("</", "<\\/"),
}.items():
    page = page.replace(k, v)
assert "%%" not in page
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(page)
print("wrote index.html", len(page))
