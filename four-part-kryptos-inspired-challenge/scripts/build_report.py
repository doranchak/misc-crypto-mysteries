#!/usr/bin/env python3
"""Generates ../index.html (run from this folder or the parent: python3 scripts/build_report.py)."""
import sys, os, re, html
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from data import *
from solve import P1_PLAIN, P2_PLAIN, P3_PLAIN, P4_PLAIN, encode_tokens, p3_encode, p4_encode

def fmt(s, n=60):
    return "\n".join(s[i:i+n] for i in range(0, len(s), n))

# sanity: never publish a report whose plaintexts do not re-encode
assert encode_tokens(P1_PLAIN, "A")[0] == P1_NUM and encode_tokens(P2_PLAIN, "SIMPLE")[0] == P2_NUM
assert p3_encode(P3_PLAIN) == P3 and p4_encode(P4_PLAIN)[0] == P4_NUM

# digit runs of the nine Part 4 blocks (from the winning solver run)
run = open(os.path.join(HERE, "p4_runs", "out_SIMPLE_1_0.txt")).read()
rows = []
for b, sc, a, c in re.findall(r"block (\d) best (\d+) span \[(\d+),(\d+)\)", run):
    rows.append(f'    <tr><td>{int(b)+1}</td><td class="num">{a}–{c}</td><td class="num">{int(c)-int(a)}</td><td class="num">{int(sc):,}</td></tr>'.replace(",", " "))

tpl = open(os.path.join(HERE, "report_template.html"), encoding="utf-8").read()
rep = {
 "@@P1_PLAIN@@": html.escape(fmt(P1_PLAIN)),
 "@@P2_PLAIN@@": html.escape(fmt(P2_PLAIN)),
 "@@P3_PLAIN@@": html.escape(fmt(P3_PLAIN)),
 "@@P4_PLAIN@@": html.escape(fmt(P4_PLAIN, 40)),
 "@@P4_SPAN_ROWS@@": "\n".join(rows),
 "@@P1_BIN_LEN@@": str(len(P1_BIN)), "@@P1_NUM_LEN@@": str(len(P1_NUM)),
 "@@P2_BIN_LEN@@": str(len(P2_BIN)), "@@P2_NUM_LEN@@": str(len(P2_NUM)),
 "@@P3_LEN@@": str(len(P3)), "@@P4_BIN_LEN@@": str(len(P4_BIN)), "@@P4_NUM_LEN@@": str(len(P4_NUM)),
 "@@P1_BIN@@": P1_BIN, "@@P2_BIN@@": P2_BIN, "@@P4_BIN@@": P4_BIN,
 "@@P1_NUM@@": P1_NUM, "@@P2_NUM@@": P2_NUM, "@@P3_CT@@": P3, "@@P4_NUM@@": P4_NUM, "@@P4_LENS@@": P4_LENS,
 "@@P1_PLAIN_JS@@": P1_PLAIN, "@@P2_PLAIN_JS@@": P2_PLAIN, "@@P3_PLAIN_JS@@": P3_PLAIN, "@@P4_PLAIN_JS@@": P4_PLAIN,
}
for k, v in rep.items(): tpl = tpl.replace(k, v)
left = re.findall(r"@@[A-Z0-9_]+@@", tpl)
assert not left, left
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(tpl)
print("wrote", os.path.join(ROOT, "index.html"), len(tpl), "bytes")
