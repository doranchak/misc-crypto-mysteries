"""Build ../index.html (the single report page) from the ciphertexts, recovered keys and result logs.
Usage: python3.11 -I build_report.py   (run from anywhere; paths are relative to this file)"""
import html, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from keys_parts12 import CYCLES1, GROUPS2, PT1_SPACED, PT2_SPACED
from ssc_machine import FIG1, ORD

ct1 = (ROOT / "src/ct1.txt").read_text().split()
ct2 = (ROOT / "src/ct2.txt").read_text().split()
ct3 = (ROOT / "src/ct3.txt").read_text().split()
key1 = {h: l for l, hs in CYCLES1.items() for h in hs.split()}
key2 = {h: l for l, hs in GROUPS2.items() for h in hs.split()}
pt1 = "".join(key1[c] for c in ct1)
pt2 = "".join(key2[c] for c in ct2)
assert pt1 == PT1_SPACED.replace(" ", "") and pt2 == PT2_SPACED.replace(" ", "")
E = html.escape

def read(p):
    f = ROOT / p
    return f.read_text() if f.exists() else ""

# ---------------------------------------------------------------- key tables
def letter_table(groups, ct, cyclic):
    cnt = Counter(ct); key = {h: l for l, hs in groups.items() for h in hs.split()}
    lc = Counter(key[c] for c in ct)
    rows = []
    for l in sorted(groups):
        hs = groups[l].split()
        cells = " ".join("<code>%s</code><sub>&times;%d</sub>" % (h, cnt[h]) for h in hs)
        rows.append("<tr><td class=L>%s</td><td>%d</td><td>%d</td><td>%s</td></tr>" % (l, lc[l], len(hs), cells))
    head = "homophones (in the cyclic order used)" if cyclic else "homophones seen (number &times; uses)"
    return ("<table class=kt><tr><th>letter</th><th>count</th><th>#homophones seen</th><th>%s</th></tr>%s</table>"
            % (head, "".join(rows)))

def number_table(key, ct):
    cnt = Counter(ct)
    cells = []
    for i in range(1, 100):
        h = "%02d" % i
        if h in key:
            cells.append("<td><b>%s</b><br>%s<sub>%d</sub></td>" % (h, key[h], cnt[h]))
        else:
            cells.append("<td class=unused>%s<br>&middot;</td>" % h)
    cells = ["<td class=unused>00<br>&middot;</td>"] + cells
    rows = ["<tr>%s</tr>" % "".join(cells[r * 10:(r + 1) * 10]) for r in range(10)]
    return "<table class=nt>%s</table>" % "".join(rows)

# ---------------------------------------------------------------- part 3 statistics
c3 = Counter(ct3)
groups4 = ["".join(ct3[i:i + 2]) for i in range(0, len(ct3), 2)]
rows3 = []
for line in [groups4[0:17], groups4[17:35], groups4[35:53], groups4[53:71]]:
    rows3.append(" ".join(line))
freq3 = " ".join("<code>%s</code>&times;%d" % (h, n) for h, n in sorted(c3.items(), key=lambda x: (-x[1], x[0])))

def parse_ranks(p, k=1):
    out = []
    for line in read(p).split("\n"):
        if line.startswith("RANK"):
            f = line.split(); d = dict(zip(f[::2], f[1::2])); out.append(d)
    return out[:k]

def conv(p, K=20):
    txt = read(p)
    if not txt: return None
    L = txt.split("\n"); pts, sc = [], []
    for i, l in enumerate(L):
        if l.startswith("RANK"):
            sc.append(float(l.split()[3])); pts.append(L[i + 1][6:])
    pts = pts[:K]
    ag = lambda a, b: sum(x == y for x, y in zip(a, b)) / max(len(a), 1)
    pr = [ag(pts[i], pts[j]) for i in range(len(pts)) for j in range(i + 1, len(pts))]
    return sc[0], sum(pr) / len(pr), sum(ag(pts[0], p) >= 0.9 for p in pts[1:]), len(pts) - 1

RUNS = [  # tag, description
    ("es_gut", "Spanish: AZdecrypt Spanish 5-grams + Gutenberg-es dictionary (190k words); decade rule; &le;5 homophones"),
    ("es_merged", "Spanish: same, dictionary Gutenberg-es + Wikipedia-es (273k words)"),
    ("es_nodec", "Spanish: merged dictionary, <b>without</b> the decade rule (&le;5 homophones only)"),
    ("eu", "Basque: Basque 5-grams + dictionary built from Leipzig Basque Wikipedia + news (409k words); decade rule"),
    ("es_digraph", "Spanish with CH and LL as single strip letters (one number &rarr; two plaintext letters), polish of the es_merged pool"),
]
run_rows = []
for tag, desc in RUNS:
    c = conv("results/part3/%s_top20.txt" % tag)
    if not c: continue
    best = parse_ranks("results/part3/%s_top20.txt" % tag)[0]
    run_rows.append("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%.2f</td><td>%d/%d</td></tr>"
                    % (tag, desc, best["score"], best["seg"], c[1], c[2], c[3]))
part3_runs = "".join(run_rows)

ctrl_rows = []
for line in read("results/controls/pool36_then_wordpolish.log").strip().split("\n"):
    m = re.match(r"c(\d+) (\S+) best: (\S+) (\S+) n>=0.9:\s+(\d+)", line.strip())
    if not m: continue
    k, tr, bs, acc, n = m.groups(); k = int(k)
    kind = "telegram-style (hand-written)" if k < 8 else "Gutenberg-es window"
    verdict = "solved" if float(acc) >= 0.9 else ("search failure (truth scores higher)" if float(tr) > float(bs) else "model failure (junk scores higher)")
    ctrl_rows.append("<tr><td>c%d</td><td>%s</td><td>%s</td><td>%s</td><td>%.0f%%</td><td>%s/36</td><td>%s</td></tr>"
                     % (k, kind, tr, bs, 100 * float(acc), n, verdict))
ctrl_table = "".join(ctrl_rows)

crib_rows = []
for line in read("results/part3/crib_summary.txt").strip().split("\n"):
    if line.strip(): crib_rows.append("<tr>%s</tr>" % "".join("<td>%s</td>" % E(x) for x in line.split("\t")))
crib_table = "".join(crib_rows)
crib_ctrl = read("results/controls/crib_control_summary.txt").strip()

data = {
    "ct1": ct1, "ct2": ct2, "ct3": ct3, "key1": key1, "key2": key2,
    "sp1": PT1_SPACED, "sp2": PT2_SPACED, "fig1": FIG1, "ord": ORD,
}
DATA = json.dumps(data, ensure_ascii=False)

TEMPLATE = (HERE / "report_template.html").read_text()
page = (TEMPLATE
        .replace("%%PT1%%", E(PT1_SPACED)).replace("%%PT2%%", E(PT2_SPACED))
        .replace("%%ANS1%%", pt1).replace("%%ANS2%%", pt2)
        .replace("%%KT1%%", letter_table(CYCLES1, ct1, True)).replace("%%KT2%%", letter_table(GROUPS2, ct2, False))
        .replace("%%NT1%%", number_table(key1, ct1)).replace("%%NT2%%", number_table(key2, ct2))
        .replace("%%CT1%%", " ".join(ct1)).replace("%%CT2%%", " ".join(ct2))
        .replace("%%CT3GROUPS%%", "<br>".join(rows3)).replace("%%CT3%%", " ".join(ct3))
        .replace("%%FREQ3%%", freq3).replace("%%NDIST3%%", str(len(c3)))
        .replace("%%NSING3%%", str(sum(1 for v in c3.values() if v == 1)))
        .replace("%%RUNS%%", part3_runs).replace("%%CTRL%%", ctrl_table)
        .replace("%%CRIBS%%", crib_table).replace("%%CRIBCTRL%%", E(crib_ctrl))
        .replace("%%DATA%%", DATA))
page = page.replace("{{", "{ {").replace("}}", "} }").replace("{%", "{ %")
assert "%%" not in page, re.findall(r"%%\w+%%", page)
(ROOT / "index.html").write_text(page)
print("wrote", ROOT / "index.html", len(page), "bytes")
